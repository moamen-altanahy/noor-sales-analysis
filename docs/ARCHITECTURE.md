# Architecture — Noor Store sales analysis 2025

**What it is.** A complete analysis of one Egyptian online store's year: 2,435 raw order rows cleaned to 2,388,
an Excel workbook with nine sheets, an Arabic PDF report with a bilingual executive summary, and a live app that
filters by category and city and exports CSV. Delivered orders: 2,864,706 EGP across 2,112 orders, average order
1,356 EGP, best month November 2025 at 317,220 EGP (11.1% of the year), Home & Kitchen about 30% of revenue, top
product the air fryer, repeat purchase rate 70.4%, return rate 5.5%.

**Live.** https://noor-sales-analysis.vercel.app · **Health.** https://noor-sales-analysis.vercel.app/api/health ·
**Code.** https://github.com/moamen-altanahy/noor-sales-analysis

## Components

| Layer | Technology | Why |
| --- | --- | --- |
| Analysis | `analysis.py` (pandas) | cleaning, the KPIs, the charts and the Excel export in one reproducible script |
| Reports | `report.py` (PDF), `executive_summary.py` (bilingual one-pager) | the deliverables a shop owner actually reads |
| API | FastAPI (`app/main.py`) with `app/aggregates.py`, `app/audit.py`, `app/hardening.py`, `app/observability.py` | the same analysis over HTTP with filters and CSV |
| Data | Postgres in production, SQLite in tests | the cleaned rows are the table the API filters |
| Frontend | server-rendered HTML (`app/ui.py`) plus the static `dashboard.html` | the app for the live link, the static page for an offline look |
| Hosting | Vercel Python runtime; Neon Postgres | the repo is the deployment |

## Data model

| Table | Carries |
| --- | --- |
| `orders` | the cleaned order rows: date, category, product, city, channel, payment, quantity, price, status |
| `month_notes` | a note per month, written by the owner |
| `audit_log` | every note written, with actor and request id |
| `error_events` | browser and server errors |

Invariants: the raw file is never edited — cleaning is a step in `analysis.py` that drops the 47 bad rows and is
reported (2,435 → 2,388); only delivered orders count toward revenue, which is why the totals differ from the
raw file's; a month note needs a real month.

## Routes

- `GET /` the app, `GET /api/health`, `GET /api/meta`, `GET /api/analysis`, `GET /api/report.csv`,
  `GET /api/orders.csv`, `GET /api/month-notes`, `POST /api/month-notes`, `GET /status`

## Where the numbers on the status page come from

CI runs the analysis tests and the API tests with coverage, runs `tests/e2e_http.py` against the started app, runs
the load test, and `status_report.py` writes `status.json`. The committed file records 44 tests passed and 0
failed, and a load block of 200 requests with 200 errors — so the test count is usable and the p95 is not.

## Known limits

- The load block in the committed `status.json` records an error on every request; the response-time figure is
  not a performance claim until a clean run replaces it.
- A restore drill runs and its report is committed: `scripts/restore-drill.py` restores a backup into a scratch database and compares every table's row count; the last run compared 1 tables and 2388 rows and they matched (`docs/restore-drill.json`).
- The store data is a generated dataset shaped to a realistic Egyptian store, not a live shop's export.
