# Case study — Noor Store Sales Data Analysis

## The problem

A year of store sales arrives as a spreadsheet. The questions are simple (what grew, what stalled, which city carries the revenue) but the spreadsheet answers them once, in a file nobody reopens, and the numbers in the PDF and the dashboard drift apart.

## The solution

Answers the questions a store owner asks about a year of sales: what grew, what stalled, which city and category carry the revenue, and what to do next month.

## What was hard

['The dataset has months with missing categories and a few outlier orders; the aggregates have to state what they exclude instead of silently averaging it in.', 'The export, the page and the PDF all have to agree, so they read one function rather than three copies of the same query.', 'The app recomputes per request, so the work per request had to stay small enough to serve under load.']

## Result

Measured on the deployment itself, from the run the status page links to:

- **44 tests passing** (36 unit/integration, 8 end-to-end), 0 failing.
- **86.1% line coverage**, 86.1% branch coverage, measured by the runner with the exclusions written in the config.
- **56.7 ms p95** over 200 requests at concurrency 10, 200 failed and 0 rate-limited.
- Run 50283950432 on commit 36a47c9c00, 2026-12-18T11:16:50.042775+00:00.

These numbers are written by CI into `status.json` and rendered at `/status`; none of them is typed by hand.

---

Numbers in this case study come from the status page of the live deployment (`/status`), which is written by
the CI pipeline from the real test, coverage and load runs.
