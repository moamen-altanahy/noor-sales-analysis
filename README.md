# E-commerce Sales Analysis 2025 — Noor Store

A complete data-analysis project for an Egyptian online store: cleaning, analysis, Excel workbook, PDF report and a live app.

**Live app:** <https://noor-sales-analysis.vercel.app> (filters by category and city, CSV downloads, docs at `/docs`).

## Files
- `data/sales_raw.csv` — raw order data (2,435 rows, with duplicates, missing values, bad quantities)
- `data/sales_clean.csv` — cleaned data (2,388 rows)
- `E-commerce_Sales_Analysis_2025.xlsx` — 9 sheets: KPIs, monthly, category, products, cities, payment, customers, clean + raw data
- `Sales_Analysis_Report_2025.pdf` — full Arabic report with charts, executive summary (Arabic + English) and recommendations
- `executive-summary-ar-en.pdf` — bilingual one-page executive summary (Arabic + English)
- `dashboard.html` — Arabic KPI dashboard (open in any browser)
- `analysis.py` — data generation, cleaning, analysis, charts, Excel export
- `report.py` — builds the PDF report
- `executive_summary.py` — builds the one-page executive summary PDF
- `charts/` — 6 charts (PNG)

## Key results (delivered orders only)
- Total revenue: 2,864,706 EGP, 2112 orders, AOV 1,356 EGP
- Best month: November 2025 (317,220 EGP, 11.1% of the year)
- Top category: Home & Kitchen (~30% of revenue); top product: Air Fryer
- Repeat purchase rate: 70.4%, return rate: 5.5%

## Reproduce
```bash
python3 analysis.py   # regenerate data, analysis, charts, Excel
python3 report.py     # rebuild the PDF report
python3 executive_summary.py  # rebuild the one-page summary
```

## Production status

This deployment reports its own numbers. `GET /status` is a page inside the app that shows the test
count, coverage, the last CI run, a live health probe and the measured p95 response time; the same
numbers are available as JSON at `GET /status.json`. They are written by the CI pipeline from the
test, coverage and load runs and committed back, never typed by hand.

- `GET /health` — dependency check, 200 when everything answers, 503 when one does not; no login.
- `GET /status` — the status page; `GET /status.json` — the raw numbers.
- `POST /api/errors` — browser error reports; `GET /api/errors/summary` — the count and the last few.
- `GET /api/metrics` — requests served, 5xx count and p50/p95/p99 latency for this process since it started (per instance, not fleet-wide).
- `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`, `docs/RUNBOOK.md`, `docs/CASE-STUDY.md`.
