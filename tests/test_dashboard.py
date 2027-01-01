"""The dashboard page and the star export have to agree, and both have to be reproducible."""
import csv
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "dashboard" / "dashboard.html"
FACT = ROOT / "data" / "star" / "fact_sales.csv"


def rows():
    with open(FACT, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_the_page_is_built_from_the_exported_fact_table():
    html = PAGE.read_text(encoding="utf-8")
    assert '"fact":%d' % len(rows()) in html


def test_the_page_carries_both_languages_and_starts_in_english():
    html = PAGE.read_text(encoding="utf-8")
    assert '<html lang="en" dir="ltr">' in html
    assert "العربية" in html
    assert '"ar"' in html


def test_the_word_demo_is_not_in_the_page():
    html = PAGE.read_text(encoding="utf-8")
    assert not re.search(r"\bdemo\b", html, re.I)


def test_regenerating_the_page_changes_nothing():
    before = PAGE.read_bytes()
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_dashboard.py")], check=True,
                   cwd=str(ROOT), capture_output=True)
    assert PAGE.read_bytes() == before


def test_the_dashboard_is_served_as_a_page_not_an_api_answer():
    """The page carries its own inline script and styles; the API policy would blank it."""
    from fastapi.testclient import TestClient
    from app.main import app

    response = TestClient(app).get("/dashboard")
    assert response.status_code == 200
    csp = response.headers.get("content-security-policy", "")
    assert "script-src" in csp and "unsafe-inline" in csp, csp
