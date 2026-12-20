# Technical decisions — Noor Store analysis

## D-001 — Clean in a script, keep the raw file

**Chosen.** `data/sales_raw.csv` (2,435 rows) stays untouched; `analysis.py` produces `data/sales_clean.csv`
(2,388 rows) and reports what it dropped.
**Rejected.** Cleaning the file once and shipping only the clean version.
**Why.** The 47 dropped rows are part of the story, and a reviewer has to be able to re-run the cleaning and get
the same result.
**Cost.** Two files to keep in step, and every downstream artifact has to name which one it used.

## D-002 — Delivered orders only

**Chosen.** Revenue and every KPI count delivered orders (2,112 of the 2,388), which is why the headline is
2,864,706 EGP and not the raw sum.
**Rejected.** Summing every row, which inflates revenue with cancellations and returns.
**Why.** A shop owner reading "revenue" means money that was actually collected.
**Cost.** The return rate (5.5%) has to be reported next to revenue or the number looks better than the business.

## D-003 — The same analysis behind the API and in the files

**Chosen.** The app, the Excel workbook and the PDF are built from the same cleaned data and the same rules.
**Rejected.** A dashboard with its own queries that drift from the report.
**Why.** Two answers to "what was revenue in November" destroys trust in both.
**Cost.** A change to a definition means regenerating the workbook and the PDF, not only the app.

## D-004 — Notes are rows with an audit trail

**Chosen.** `POST /api/month-notes` writes a note per month plus an `audit_log` row with actor and request id.
**Rejected.** A free-text field in the page.
**Why.** "November was high because of the air-fryer campaign" is context the next reader needs, with a date.
**Cost.** One more table and one more list to read.

## D-005 — Numbers on the status page come from the run

**Chosen.** `status_report.py` writes `status.json` from the test, e2e and load outputs.
**Rejected.** Typed numbers.
**Why.** A generated file exposes a broken run instead of hiding it.
**Cost.** The current file exposes one: the load block records 200 errors in 200 requests, so the p95 it prints
is meaningless until a clean run replaces it.

## Limits of the free tier

- A restore drill runs and its report is committed: `scripts/restore-drill.py` restores a backup into a scratch database and compares every table's row count; the last run compared 1 tables and 2388 rows and they matched (`docs/restore-drill.json`).
- No staging deployment is live yet: the branch and the Vercel project exist and the deploy is scheduled.
- The load numbers in the committed status file come from a failing run.
