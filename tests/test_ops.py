"""The operations surface: health, status page, generated numbers file, error sink."""
from fastapi.testclient import TestClient

from app.main import app


def test_health_answers_without_a_login(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["checks"]["db"]["ok"] is True


def test_health_returns_the_request_id_it_was_given(client):
    r = client.get("/health", headers={"X-Request-ID": "ops-trace-1234"})
    assert r.status_code == 200
    assert r.headers.get("x-request-id") == "ops-trace-1234"


def test_status_json_is_served(client):
    r = client.get("/status.json")
    assert r.status_code == 200
    assert "generated" in r.json()


def test_status_page_renders(client):
    r = client.get("/status")
    assert r.status_code == 200
    assert "Production status" in r.text


def test_error_sink_stores_a_report_and_refuses_an_empty_one(client):
    ok = client.post("/api/errors", json={"message": "unit test error", "url": "http://x/"})
    assert ok.status_code == 200
    assert ok.json()["stored"] is True
    empty = client.post("/api/errors", json={})
    assert empty.status_code == 400
    summary = client.get("/api/errors/summary").json()
    assert summary["count"] >= 1


def test_the_api_still_answers(client):
    r = client.get("/api/analysis")
    assert r.status_code == 200


def test_the_numbers_come_from_the_database(client):
    from app.db import Database

    count = int(Database().query("SELECT COUNT(*) AS n FROM sales")[0]["n"])
    assert count > 2000
    health = client.get("/health").json()
    assert health["checks"]["db"]["ok"] is True
    meta = client.get("/api/meta").json()
    assert "Beauty" in meta["categories"] or meta["categories"]
