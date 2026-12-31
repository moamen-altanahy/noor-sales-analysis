"""The star schema is exported from the database, and its keys hold."""
import csv
from pathlib import Path

import pytest

from app.db import Database
from scripts.export_star import export


@pytest.fixture()
def exported(tmp_path):
    return export(Database(), tmp_path), tmp_path


def _read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_the_export_writes_one_row_per_row_in_the_database(exported):
    counts, _ = exported
    db = Database()
    assert counts["fact_sales"] == db.query("SELECT COUNT(*) AS n FROM sales")[0]["n"]
    assert counts["dim_date"] == db.query("SELECT COUNT(DISTINCT month) AS n FROM sales")[0]["n"]
    assert counts["dim_product"] == db.query(
        "SELECT COUNT(*) AS n FROM (SELECT DISTINCT product, category FROM sales) AS p")[0]["n"]
    assert counts["dim_city"] == db.query("SELECT COUNT(DISTINCT city) AS n FROM sales")[0]["n"]


def test_every_fact_key_has_its_dimension_row(exported):
    _, path = exported
    dates = {r["date_key"] for r in _read(path / "dim_date.csv")}
    products = {r["product"] for r in _read(path / "dim_product.csv")}
    cities = {r["city"] for r in _read(path / "dim_city.csv")}
    payments = {r["payment_method"] for r in _read(path / "dim_payment.csv")}
    statuses = {r["status"] for r in _read(path / "dim_status.csv")}

    facts = _read(path / "fact_sales.csv")
    assert facts, "the sales fact is empty"
    assert {r["date_key"] for r in facts} <= dates
    assert {r["product"] for r in facts} <= products
    assert {r["city"] for r in facts} <= cities
    assert {r["payment_method"] for r in facts} <= payments
    assert {r["status"] for r in facts} <= statuses


def test_the_fact_carries_what_a_margin_and_discount_model_needs(exported):
    _, path = exported
    rows = _read(path / "fact_sales.csv")
    for row in rows[:50]:
        gross = float(row["gross_egp"])
        revenue = float(row["revenue_egp"])
        discount = float(row["discount_egp"])
        assert round(gross - revenue, 2) == round(discount, 2)


def test_no_value_came_back_as_a_python_bytes_literal(exported):
    counts, path = exported
    for name in counts:
        for row in _read(path / f"{name}.csv"):
            for value in row.values():
                assert not value.startswith("b'") and not value.startswith('b"'), f"{name}.csv carries {value!r}"


def test_the_committed_files_are_that_export(exported):
    counts, path = exported
    committed = Path(__file__).resolve().parents[1] / "data" / "star"
    for name, n in counts.items():
        shipped = _read(committed / f"{name}.csv")
        assert list(shipped[0].keys()) == list(_read(path / f"{name}.csv")[0].keys())
        assert len(shipped) == n, f"data/star/{name}.csv is stale: {n} rows in the database"
