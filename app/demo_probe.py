"""A real transaction that fails on purpose, so a visitor can watch a rollback instead of reading about one.

The probe inserts a row into the sales table, raises immediately after the insert, rolls back, and
reports the row count before and after. If the rollback had not worked the two numbers would differ.
"""

PROBE = {
    "order_id": "DEMO-ROLLBACK-PROBE",
    "order_date": "1999-01-01",
    "customer_id": None,
    "product": "demo probe",
    "category": "demo probe",
    "quantity": 1,
    "unit_price_egp": 1.0,
    "discount_pct": 0.0,
    "city": "demo probe",
    "payment_method": "demo probe",
    "status": "demo probe",
    "revenue_egp": 1.0,
    "month": "1999-01",
}


def _sql(database, sql):
    return sql.replace("?", "%s") if database.pg else sql


def rollback_probe(database):
    con = database._connect()
    try:
        cur = con.cursor()

        def count():
            cur.execute(_sql(database, "SELECT COUNT(*) AS n FROM sales"))
            row = cur.fetchone()
            return row["n"] if isinstance(row, dict) else list(row)[0]

        before = count()
        failed = None
        try:
            cols = ", ".join(PROBE.keys())
            marks = ", ".join(["?"] * len(PROBE))
            cur.execute(_sql(database, f"INSERT INTO sales ({cols}) VALUES ({marks})"), tuple(PROBE.values()))
            raise RuntimeError("the demo fails on purpose, right after the insert")
        except RuntimeError as exc:
            failed = str(exc)
            con.rollback()
        after = count()
        return {
            "table": "sales",
            "before": before,
            "after": after,
            "inserted": False,
            "error": failed,
            "note": "a real transaction: the insert ran, then failed, then rolled back",
        }
    finally:
        con.close()
