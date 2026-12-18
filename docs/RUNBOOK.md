# Runbook — Noor Store Sales Data Analysis

## Run it locally

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open http://127.0.0.1:8000/health — it answers `{"status":"ok"}` when the database is reachable.

## Environment

| Variable | Meaning |
| --- | --- |
| `PORT` | Port the app listens on |
| `DATABASE_URL` | Database connection string where the project uses a server |
| `RATE_LIMIT` / `WRITE_LIMIT_PER_HOUR` | Per-client request budgets |
| `GIT_COMMIT` | Commit shown on `/health`; CI sets it |
| `APP_VERSION` | Version shown on `/health` |

## Tests

```bash
python -m pytest -q
node scripts/load-test.mjs        # p95 against a running copy
```

## Deploy

Push to `main`; CI runs the suite, writes `status.json`, commits it back, and the host deploys that commit.
Push to `staging` for the second deployment with its own data.

## Rollback

Revert the bad commit on `main` and push. The host redeploys the previous commit; `status.json` follows it,
so the status page always describes the code that is serving.

## Restore from backup

The data is a committed CSV (`data/sales_clean.csv`) built from `data/sales_raw.csv` by `analysis.py`; restoring means re-running that script, which is deterministic.

## When something looks wrong

1. `curl -s <url>/health` — 503 means a dependency is down; the body names which one.
2. `<url>/status` — the numbers from the last CI run, including the run link.
3. Grep the log for the request id the user reported: `requestId=<id>`.
4. `curl -s <url>/api/errors/summary` — the last client-side errors with their request ids.
