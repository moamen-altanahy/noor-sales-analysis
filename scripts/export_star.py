"""Export the dashboard's star schema from the database, as CSV a BI tool can load.

The dashboard's own table is already in the database (app/seed.py loads the sales file into it);
this writes it out as a star: one fact per order line, and a dimension per thing you filter by.
Nothing here is typed by hand.

    python -m scripts.export_star            # writes data/star/
    python -m scripts.export_star --out /tmp/star
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:  # so `python scripts/export_star.py` works as well as -m
    sys.path.insert(0, str(ROOT))

from app.db import Database  # noqa: E402

DEFAULT_OUT = ROOT / "data" / "star"

# Dimensions first, then the fact that points at them. Each dimension is written from what the
# fact references, so the model never carries a key with no row behind it.
FILES: list[tuple[str, str]] = [
    ("dim_date", """
        SELECT DISTINCT month AS date_key,
               CAST(SUBSTR(month, 1, 4) AS INTEGER) AS year,
               CAST(SUBSTR(month, 6, 2) AS INTEGER) AS month_num
        FROM sales ORDER BY month
    """),
    ("dim_product", """
        SELECT DISTINCT product, category FROM sales ORDER BY category, product
    """),
    ("dim_city", "SELECT DISTINCT city FROM sales ORDER BY city"),
    ("dim_payment", "SELECT DISTINCT payment_method FROM sales ORDER BY payment_method"),
    ("dim_status", "SELECT DISTINCT status FROM sales ORDER BY status"),
    ("fact_sales", """
        SELECT order_id, month AS date_key, order_date, customer_id, product, category, city,
               payment_method, status, quantity, unit_price_egp, discount_pct, revenue_egp,
               ROUND(quantity * unit_price_egp, 2) AS gross_egp,
               ROUND(quantity * unit_price_egp - revenue_egp, 2) AS discount_egp
        FROM sales ORDER BY order_date, order_id
    """),
]


def _cell(value):
    """A driver can hand back bytes on a database whose encoding it cannot read; CSV needs text."""
    return value.decode("utf-8", "replace") if isinstance(value, bytes) else value


def export(db: Database, out: Path) -> dict:
    """Write every file above and return the row count written for each."""
    out.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for name, sql in FILES:
        rows = db.query(sql)
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            if rows:
                writer.writerow(list(rows[0].keys()))
                for row in rows:
                    writer.writerow([_cell(row[k]) for k in rows[0].keys()])
        counts[name] = len(rows)
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export the sales star schema as CSV")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args(argv)
    counts = export(Database(), Path(args.out))
    for name, n in counts.items():
        print(f"{name}: {n} rows")
    if not counts.get("fact_sales"):
        print("no sales rows: the database is empty", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
