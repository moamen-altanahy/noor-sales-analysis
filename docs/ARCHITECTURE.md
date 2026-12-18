# Architecture — Noor Store Sales Data Analysis

تحليل بيانات مبيعات متجر نور

## What it does

Answers the questions a store owner asks about a year of sales: what grew, what stalled, which city and category carry the revenue, and what to do next month.

## Shape

- Runtime: Python 3.11, FastAPI, pandas-free CSV pipeline, static dashboard
- Entry points: api/index.py (Vercel function), app/main.py (API + page), data/sales_clean.csv (dataset)
- Data: a `sales` table in Postgres (SQLite locally) loaded from `data/sales_clean.csv` by `app/seed.py`, with indexes on month, city, category and their combination; the API filters in SQL and aggregates the selected rows
- Operations endpoints added by the production kit: `GET /health`, `GET /status`, `GET /status.json`,
  `POST /api/errors`, `GET /api/errors/summary`.

## Request path

1. A request arrives with (or is given) an `X-Request-ID`. Every response carries it back.
2. Security headers are set once, in one place, before any route runs.
3. Writes pass a per-client rate limit whose budget comes from the environment, so CI can raise it.
4. The route validates its input, runs its query or transaction, and answers JSON.
5. The access log writes one JSON object per line: timestamp, level, request id, method, path, status, duration.
6. An unexpected failure answers a JSON error with the request id and logs the stack under the same id, so a
   user's screenshot can be traced to one log line.

## Routes

- `GET /api/summary`
- `GET /api/monthly`
- `GET /api/categories`
- `GET /api/cities`
- `GET /api/export.csv`

## Where the numbers on /status come from

`.github/workflows/ci.yml` runs the test suite with coverage, starts the app, runs the end-to-end checks and
the load test, then `scripts/status-report.mjs` (or `status_report.py`) writes `status.json` from those
outputs and commits it back with `[skip ci]`. The deployed app serves that file at `/status.json` and renders
it at `/status`. No number on that page is typed by hand.

## Health

`/health` checks the dependencies the app cannot work without (the database, and the cache where there is
one) and answers 200 when they respond, 503 when one does not. It never needs a login, so a monitor can call it.

## Limits of the free tier

See `docs/DECISIONS.md`, section "Limits of the free tier".
