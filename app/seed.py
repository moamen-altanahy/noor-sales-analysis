"""Puts the sales file into the database once, with the indexes the filters use.

The CSV stays the source of the data; the database is what the API queries. Re-running is safe:
the table is only filled when it is empty.
"""
import csv
import os

from .db import Database

CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sales_clean.csv")

COLUMNS = [
    ("order_id", "text"), ("order_date", "text"), ("customer_id", "text"), ("product", "text"),
    ("category", "text"), ("quantity", "integer"), ("unit_price_egp", "double precision"),
    ("discount_pct", "double precision"), ("city", "text"), ("payment_method", "text"),
    ("status", "text"), ("revenue_egp", "double precision"), ("month", "text"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
  order_id text PRIMARY KEY,
  order_date text NOT NULL,
  customer_id text,
  product text NOT NULL,
  category text NOT NULL,
  quantity integer NOT NULL,
  unit_price_egp double precision NOT NULL,
  discount_pct double precision NOT NULL,
  city text NOT NULL,
  payment_method text NOT NULL,
  status text NOT NULL,
  revenue_egp double precision NOT NULL,
  month text NOT NULL
)
"""

INDEXES = [
    "CREATE INDEX IF NOT EXISTS sales_month_idx ON sales (month)",
    "CREATE INDEX IF NOT EXISTS sales_city_idx ON sales (city)",
    "CREATE INDEX IF NOT EXISTS sales_category_idx ON sales (category)",
    "CREATE INDEX IF NOT EXISTS sales_month_city_category_idx ON sales (month, city, category)",
    "CREATE INDEX IF NOT EXISTS sales_status_idx ON sales (status)",
]


def ensure(db=None):
    """Create the table and its indexes, then load the file once. Returns the row count."""
    db = db or Database()
    db.executescript(SCHEMA)
    for statement in INDEXES:
        db.executescript(statement)
    count = db.query("SELECT COUNT(*) AS n FROM sales")[0]["n"]
    if count:
        return int(count)
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    placeholders = ",".join("?" for _ in COLUMNS)
    columns = ",".join(name for name, _ in COLUMNS)
    con = db._connect()
    try:
        payload = [
            (
                r["order_id"], r["order_date"], r["customer_id"], r["product"], r["category"],
                int(float(r["quantity"])), float(r["unit_price_egp"]), float(r["discount_pct"]),
                r["city"], r["payment_method"], r["status"], float(r["revenue_egp"]), r["month"],
            )
            for r in rows
        ]
        if db.pg:
            placeholders = placeholders.replace("?", "%s")
        cur = con.cursor()
        try:
            cur.executemany(f"INSERT INTO sales ({columns}) VALUES ({placeholders})", payload)
        finally:
            cur.close()
        con.commit()
    finally:
        con.close()
    return len(rows)
