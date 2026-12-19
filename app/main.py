"""Live API: Noor Store 2025 sales analysis, computed from data/sales_clean.csv on every request."""
import csv
import io
import logging
import os
from collections import defaultdict

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response

from pydantic import BaseModel

from . import hardening, month_notes, whats_new
from .ui import PAGE

log = logging.getLogger("noor.sales")

from .db import Database
from . import seed as seed_data

_db = None


def db():
    """One database handle per process: Postgres when DATABASE_URL is set, SQLite otherwise."""
    global _db
    if _db is None:
        _db = Database()
        seed_data.ensure(_db)
    return _db


def _distinct(column):
    return [r["v"] for r in db().query(f"SELECT DISTINCT {column} AS v FROM sales ORDER BY v")]


ROWS = []  # kept for callers that import it; the rows themselves now come from the database
CATS = _distinct("category")
CITIES = _distinct("city")
MONTHS = _distinct("month")
ROW_COUNT = int(db().query("SELECT COUNT(*) AS n FROM sales")[0]["n"])

app = FastAPI(title="Noor Store sales analysis", docs_url="/docs", redoc_url=None)
app.add_middleware(hardening.Hardening)

# Operations surface (ops/kit_fastapi.py): /health, /status, /status.json and the error sink.
from ops import kit_fastapi as kit  # noqa: E402


def _dataset_ready():
    if not int(db().query("SELECT COUNT(*) AS n FROM sales")[0]["n"]):
        raise RuntimeError("the sales table is empty")


from app.demo_probe import rollback_probe  # noqa: E402

kit.install(app, app_name="Noor Store Sales Analysis", db_check=_dataset_ready,
            demo_txn=lambda: rollback_probe(db()))


@app.exception_handler(Exception)
async def _unhandled(request: Request, exc: Exception):
    """One JSON answer for an unexpected failure, with an id the log also carries."""
    rid = getattr(request.state, "request_id", hardening.new_id())
    log.exception("unhandled error request_id=%s path=%s", rid, request.url.path)
    return JSONResponse(
        {"detail": "server error; reference %s" % rid, "code": "server_error", "request_id": rid},
        status_code=500,
    )

def _csv(name, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return Response("\ufeff" + buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename=" + name})


def pick(category, city, frm, to):
    """The filter runs in the database, on the indexed columns; the aggregation runs on the result."""
    where, params = [], []
    if category != "ALL":
        where.append("category = ?")
        params.append(category)
    if city != "ALL":
        where.append("city = ?")
        params.append(city)
    if frm:
        where.append("month >= ?")
        params.append(frm)
    if to:
        where.append("month <= ?")
        params.append(to)
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    return db().query(f"SELECT * FROM sales {clause} ORDER BY order_date, order_id", tuple(params))


_CACHE = {}
_CACHE_MAX = 256


def compute_cached(category, city, frm, to):
    """The dataset is read once at start-up, so a filter combination is computed once."""
    key = (category, city, frm, to)
    if key in _CACHE:
        return _CACHE[key]
    if len(_CACHE) >= _CACHE_MAX:
        _CACHE.clear()
    value = compute(category, city, frm, to)
    _CACHE[key] = value
    return value


def check_filters(category, city, frm, to):
    """Reject a filter that matches nothing instead of answering with empty charts."""
    if category != "ALL" and category not in CATS:
        raise HTTPException(400, "unknown category; use ALL or one of: " + ", ".join(CATS))
    if city != "ALL" and city not in CITIES:
        raise HTTPException(400, "unknown city; use ALL or one of: " + ", ".join(CITIES))
    for label, value in (("frm", frm), ("to", to)):
        if value and value not in MONTHS:
            raise HTTPException(
                400, "unknown month in %s; use YYYY-MM from %s to %s" % (label, MONTHS[0], MONTHS[-1])
            )


def compute(category, city, frm, to):
    rows = pick(category, city, frm, to)
    deliv = [r for r in rows if r["status"] == "Delivered"]
    rev = sum(r["revenue_egp"] for r in deliv)
    customers = defaultdict(int)
    for r in deliv:
        customers[r["customer_id"]] += 1
    repeat = sum(1 for n in customers.values() if n > 1)
    kpi = {"revenue": round(rev, 2), "orders": len(deliv),
           "aov": round(rev / len(deliv), 2) if deliv else None,
           "customers": len(customers),
           "repeat_rate": round(repeat / len(customers), 4) if customers else None,
           "return_rate": round(sum(1 for r in rows if r["status"] == "Returned") / len(rows), 4) if rows else None,
           "cancel_rate": round(sum(1 for r in rows if r["status"] == "Cancelled") / len(rows), 4) if rows else None,
           "lines": len(rows)}

    def group(key):
        g = defaultdict(lambda: [0.0, 0])
        for r in deliv:
            g[r[key]][0] += r["revenue_egp"]
            g[r[key]][1] += 1
        tot = rev or 1
        return [{"name": k, "revenue": round(v[0], 2), "orders": v[1], "share": round(v[0] / tot, 4)}
                for k, v in sorted(g.items(), key=lambda kv: -kv[1][0])]

    monthly = group("month")
    monthly.sort(key=lambda x: x["name"])
    prev = None
    for m in monthly:
        m["mom"] = round(m["revenue"] / prev - 1, 4) if prev else None
        prev = m["revenue"]
    units = defaultdict(lambda: [0.0, 0])
    for r in deliv:
        units[r["product"]][0] += r["revenue_egp"]
        units[r["product"]][1] += r["quantity"]
    products = [{"name": k, "revenue": round(v[0], 2), "units": v[1]} for k, v in sorted(units.items(), key=lambda kv: -kv[1][0])]
    return {"kpi": kpi, "monthly": monthly, "categories": group("category"), "cities": group("city"),
            "payments": group("payment_method"), "products": products}


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE.replace("</body>", whats_new.BADGE + "</body>")


@app.get("/api/health")
def health(request: Request):
    return hardening.cached_json(
        request,
        {"ok": True, "rows": ROW_COUNT, "months": len(MONTHS), "dataset": "Noor Store orders 2025"},
        max_age=300,
    )


@app.get("/api/meta")
def meta(request: Request):
    return hardening.cached_json(
        request, {"categories": CATS, "cities": CITIES, "months": MONTHS}, max_age=300
    )


@app.get("/api/analysis")
def analysis(request: Request, category: str = Query(default="ALL"), city: str = Query(default="ALL"),
             frm: str = Query(default=""), to: str = Query(default="")):
    check_filters(category, city, frm, to)
    return hardening.cached_json(request, compute_cached(category, city, frm, to))


@app.get("/api/report.csv")
def report_csv(category: str = Query(default="ALL"), city: str = Query(default="ALL"),
               frm: str = Query(default=""), to: str = Query(default="")):
    check_filters(category, city, frm, to)
    a = compute_cached(category, city, frm, to)
    rows = [["section", "name", "revenue_egp", "orders", "share"]]
    for sec in ("monthly", "categories", "cities", "payments"):
        for x in a[sec]:
            rows.append([sec, x["name"], x["revenue"], x["orders"], x["share"]])
    for x in a["products"][:15]:
        rows.append(["top_products", x["name"], x["revenue"], x["units"], ""])
    return _csv("noor_sales_report.csv", rows[0], rows[1:])


@app.get("/api/orders.csv")
def orders_csv(category: str = Query(default="ALL"), city: str = Query(default="ALL"),
               frm: str = Query(default=""), to: str = Query(default="")):
    check_filters(category, city, frm, to)
    rows = pick(category, city, frm, to)
    head = ["order_id", "order_date", "customer_id", "product", "category", "quantity", "unit_price_egp",
            "discount_pct", "city", "payment_method", "status", "revenue_egp"]
    return _csv("orders.csv", head, [[r[h] for h in head] for r in rows])


MONTH_STATS = {}
for _r in db().query("SELECT month, SUM(revenue_egp) AS revenue, COUNT(*) AS orders FROM sales GROUP BY month"):
    MONTH_STATS[_r["month"]] = {"month": _r["month"], "revenue": float(_r["revenue"]), "orders": int(_r["orders"])}
for _s in MONTH_STATS.values():
    _s["revenue"] = round(_s["revenue"], 2)
PAGE = PAGE.replace("{months}", "".join("<option>%s</option>" % m_ for m_ in MONTHS))


class NoteIn(BaseModel):
    month: str
    body: str


def _with_month(row):
    out = dict(row)
    stats = MONTH_STATS.get(row["month"], {"revenue": 0.0, "orders": 0})
    out["revenue"] = stats["revenue"]
    out["orders"] = stats["orders"]
    return out


@app.get("/api/month-notes")
def get_month_notes():
    if not month_notes.enabled():
        raise HTTPException(503, "database not configured")
    return {"notes": [_with_month(r) for r in month_notes.list_notes()]}


@app.post("/api/month-notes", status_code=201)
def post_month_note(n: NoteIn, request: Request):
    ok, retry_after = hardening.limiter.allow(
        "note:" + hardening.client_key(request), 10, 600
    )
    if not ok:
        raise HTTPException(
            429,
            "too many notes from this client; try again in %d seconds" % retry_after,
            headers={"Retry-After": str(retry_after)},
        )
    if not month_notes.enabled():
        raise HTTPException(503, "database not configured")
    if n.month not in MONTHS:
        raise HTTPException(400, "unknown month")
    body = " ".join(n.body.split())
    if len(body) < 3 or len(body) > month_notes.NOTE_MAX:
        raise HTTPException(400, "note must be 3 to %d characters" % month_notes.NOTE_MAX)
    row = month_notes.add_note(n.month, body)
    if row is None:
        raise HTTPException(429, "note limit reached")
    return _with_month(row)
