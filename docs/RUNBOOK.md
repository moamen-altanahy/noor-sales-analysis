# Runbook — Noor Store sales analysis

## 1. Check the service

```bash
curl -s https://noor-sales-analysis.vercel.app/api/health | jq .
curl -s https://noor-sales-analysis.vercel.app/api/meta | jq .
```

`/api/health` checks the database. `/api/meta` returns the row counts and the period covered, which is the fastest
way to see that the cleaned data landed.

## 2. Rebuild the analysis and the reports

```bash
pip install -r requirements.txt
python analysis.py            # cleans, computes the KPIs, writes the charts and the Excel workbook
python report.py              # builds Sales_Analysis_Report_2025.pdf
python executive_summary.py   # builds executive-summary-ar-en.pdf
```

## 3. Run the app locally

```bash
python -m app.seed            # loads the cleaned rows into SQLite, or Postgres when DATABASE_URL is set
uvicorn app.main:app --reload # http://127.0.0.1:8000
```

## 4. Environment

| Variable | Meaning |
| --- | --- |
| `DATABASE_URL` | Postgres connection string; unset means SQLite |
| `RATE_LIMIT` | writes per client in the rolling window |
| `APP_VERSION` | reported on `/api/health` |

## 5. Tests, the way CI runs them

```bash
pytest -q                     # analysis and API tests
python tests/e2e_http.py      # end-to-end against a running app
node scripts/load-test.mjs    # 200 requests; read the error count too
python status_report.py       # writes status.json from those outputs
```

## 6. Deploy

Push to `main`; Vercel builds with the Python runtime and `DATABASE_URL` comes from the project settings.

## 7. Rollback

Revert the commit and push; Vercel redeploys the previous build. The database is external and `app/db.py` only
creates tables.

## 8. When something looks wrong

1. `GET /api/meta` — if the counts are zero the seed did not run.
2. `GET /api/analysis?category=...&city=...` — the same numbers the page shows, for one filter.
3. Compare with the workbook: the two come from the same cleaned file, so a difference means one of them is stale.
4. Read the load block in `status.json` including its error count before believing its p95.

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| Revenue differs from the workbook | one of them was built before the last data change | re-run `analysis.py` and reseed |
| A month note is missing | it was written against an unknown month | the API refuses it; read the body |
| CSV export empty | the filter matches nothing | clear the filter and try again |
| Status page numbers contradict each other | the committed file came from a bad run | re-run the pipeline |
