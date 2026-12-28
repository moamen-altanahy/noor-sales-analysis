"""The sales API's behaviour, tested against the real app and the real dataset."""
from app import main, month_notes


def note_row(month="2025-03", body="حملة رمضان"):
    return {"id": 1, "month": month, "body": body, "created_at": "2026-12-08T10:00:00+00:00"}


# --------------------------------------------------------------- error handling
def test_health_reports_the_dataset(client):
    body = client.get("/api/health").json()
    assert body["ok"] is True
    assert body["rows"] > 2000
    assert body["months"] == 12


def test_every_answer_carries_a_request_id(client):
    response = client.get("/api/health")
    assert len(response.headers["X-Request-ID"]) == 16


def test_a_safe_client_request_id_is_kept(client):
    response = client.get("/api/health", headers={"X-Request-ID": "abc123def456"})
    assert response.headers["X-Request-ID"] == "abc123def456"


def test_a_hostile_request_id_is_replaced(client):
    response = client.get("/api/health", headers={"X-Request-ID": "<script>alert(1)</script>"})
    assert "<" not in response.headers["X-Request-ID"]
    assert len(response.headers["X-Request-ID"]) == 16


def test_an_unexpected_failure_answers_json_with_the_request_id(monkeypatch):
    from fastapi.testclient import TestClient

    def boom(*_args, **_kwargs):
        raise RuntimeError("database on fire")

    monkeypatch.setattr(main, "compute_cached", boom)
    client = TestClient(main.app, raise_server_exceptions=False)
    response = client.get("/api/analysis")
    assert response.status_code == 500
    body = response.json()
    assert body["code"] == "server_error"
    assert body["request_id"] in body["detail"]
    assert response.headers["X-Request-ID"] == body["request_id"]


def test_an_unknown_path_is_a_json_404(client):
    response = client.get("/api/nope")
    assert response.status_code == 404
    assert response.headers["X-Request-ID"]


# ------------------------------------------------------------------- security
def test_security_headers_on_every_answer(client):
    response = client.get("/api/health")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "same-origin"
    assert "geolocation=()" in response.headers["Permissions-Policy"]
    assert response.headers["Strict-Transport-Security"].startswith("max-age=31536000")


def test_the_page_policy_allows_its_own_inline_code(client):
    policy = client.get("/").headers["Content-Security-Policy"]
    assert "script-src 'self' 'unsafe-inline'" in policy
    assert "frame-ancestors 'none'" in policy


def test_the_json_policy_is_strict(client):
    policy = client.get("/api/analysis").headers["Content-Security-Policy"]
    assert policy.startswith("default-src 'none'")


def test_a_cross_site_write_is_refused(client):
    response = client.post(
        "/api/month-notes",
        json={"month": "2025-03", "body": "من برّه"},
        headers={"Sec-Fetch-Site": "cross-site"},
    )
    assert response.status_code == 403
    assert response.json()["code"] == "cross_site_request"


def test_notes_are_limited_per_client(client, monkeypatch):
    monkeypatch.setattr(month_notes, "enabled", lambda: True)
    monkeypatch.setattr(month_notes, "add_note", lambda month, body: note_row(month, body))
    codes = []
    for _ in range(12):
        codes.append(
            client.post("/api/month-notes", json={"month": "2025-03", "body": "سبب التحرك"}).status_code
        )
    assert 429 in codes
    last = client.post("/api/month-notes", json={"month": "2025-03", "body": "سبب التحرك"})
    assert last.status_code == 429
    assert int(last.headers["Retry-After"]) > 0


# ------------------------------------------------------------------ analysis
def test_the_default_analysis_adds_up(client):
    body = client.get("/api/analysis").json()
    assert body["kpi"]["revenue"] > 0
    assert body["kpi"]["orders"] > 0
    assert len(body["monthly"]) == 12
    assert body["categories"] and body["products"]


def test_a_category_filter_narrows_the_numbers(client):
    full = client.get("/api/analysis").json()
    part = client.get("/api/analysis", params={"category": "Beauty"}).json()
    assert 0 < part["kpi"]["revenue"] < full["kpi"]["revenue"]
    assert len(part["categories"]) == 1


def test_a_city_filter_narrows_the_numbers(client):
    part = client.get("/api/analysis", params={"city": "Cairo"}).json()
    assert part["cities"][0]["name"] == "Cairo"


def test_a_month_range_keeps_only_those_months(client):
    body = client.get("/api/analysis", params={"frm": "2025-05", "to": "2025-07"}).json()
    assert [m["name"] for m in body["monthly"]] == ["2025-05", "2025-06", "2025-07"]


def test_an_unknown_category_is_refused_with_the_valid_ones(client):
    response = client.get("/api/analysis", params={"category": "Nope"})
    assert response.status_code == 400
    assert "Beauty" in response.json()["detail"]


def test_an_unknown_city_is_refused(client):
    assert client.get("/api/analysis", params={"city": "Nope"}).status_code == 400


def test_an_impossible_month_is_refused(client):
    assert client.get("/api/analysis", params={"frm": "2024-01"}).status_code == 400


def test_the_same_filters_are_computed_once():
    first = main.compute_cached("ALL", "ALL", "", "")
    second = main.compute_cached("ALL", "ALL", "", "")
    assert first is second


def test_analysis_answers_304_to_a_repeat_visit(client):
    first = client.get("/api/analysis")
    etag = first.headers["ETag"]
    second = client.get("/api/analysis", headers={"If-None-Match": etag})
    assert second.status_code == 304
    assert second.content == b""


def test_meta_answers_304_to_a_repeat_visit(client):
    first = client.get("/api/meta")
    second = client.get("/api/meta", headers={"If-None-Match": first.headers["ETag"]})
    assert second.status_code == 304


# ------------------------------------------------------------------ downloads
def test_the_report_csv_is_a_download(client):
    response = client.get("/api/report.csv", params={"category": "Beauty"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "attachment; filename=noor_sales_report.csv" in response.headers["content-disposition"]
    lines = response.text.lstrip("\ufeff").strip().splitlines()
    assert lines[0].startswith("section,name,revenue_egp")
    assert len(lines) > 10


def test_the_orders_csv_matches_the_filter(client):
    body = client.get("/api/analysis", params={"city": "Cairo"}).json()
    rows = client.get("/api/orders.csv", params={"city": "Cairo"}).text.strip().splitlines()
    assert len(rows) - 1 == body["kpi"]["lines"]


# ------------------------------------------------------------------ month notes
def test_notes_answer_503_when_no_database_is_configured(client):
    response = client.get("/api/month-notes")
    assert response.status_code == 503


def test_a_note_on_an_unknown_month_is_refused(client, monkeypatch):
    monkeypatch.setattr(month_notes, "enabled", lambda: True)
    response = client.post("/api/month-notes", json={"month": "2024-01", "body": "سبب التحرك"})
    assert response.status_code == 400


def test_a_note_that_is_too_short_is_refused(client, monkeypatch):
    monkeypatch.setattr(month_notes, "enabled", lambda: True)
    response = client.post("/api/month-notes", json={"month": "2025-03", "body": "ا"})
    assert response.status_code == 400


def test_a_saved_note_comes_back_with_the_month_numbers(client, monkeypatch):
    monkeypatch.setattr(month_notes, "enabled", lambda: True)
    monkeypatch.setattr(month_notes, "add_note", lambda month, body: note_row(month, body))
    response = client.post(
        "/api/month-notes", json={"month": "2025-03", "body": "  حملة   رمضان  "}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["body"] == "حملة رمضان"
    assert body["revenue"] > 0 and body["orders"] > 0


def test_the_note_list_carries_the_month_revenue(client, monkeypatch):
    monkeypatch.setattr(month_notes, "enabled", lambda: True)
    monkeypatch.setattr(month_notes, "list_notes", lambda: [note_row()])
    body = client.get("/api/month-notes").json()
    assert body["notes"][0]["month"] == "2025-03"
    assert body["notes"][0]["revenue"] > 0


def test_the_page_carries_the_what_changed_badge(client):
    body = client.get("/").text
    assert "upgrade-badge" in body
    badge = body.split('id="upgrade-badge"', 1)[1].split("</script>", 1)[0]
    # the chip carries no typed count: it reads this app's own status.json, so it cannot drift
    assert "fetch('/status.json'" in badge
    assert '"tests":' not in badge
    assert "what changed" in body


def test_api_metrics_reports_latency_percentiles(client):
    client.get('/api/health')
    r = client.get('/api/metrics')
    assert r.status_code == 200
    body = r.json()
    assert body['requests'] >= 1
    assert isinstance(body['errors5xx'], int)
    assert body['latencyMs']['p50'] is not None
    assert body['latencyMs']['p95'] >= body['latencyMs']['p50']
    assert 'per process' in body['note']


def test_health_reports_the_commit_that_answered(client):
    body = client.get('/api/health').json()
    assert body.get('commit'), 'health must say which build answered'
    assert len(body['commit']) <= 12
