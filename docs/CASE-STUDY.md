# Case study — Noor Store Sales Data Analysis

## The problem

A year of store sales arrives as a spreadsheet. The questions are simple (what grew, what stalled, which city carries the revenue) but the spreadsheet answers them once, in a file nobody reopens, and the numbers in the PDF and the dashboard drift apart.

## The solution

Answers the questions a store owner asks about a year of sales: what grew, what stalled, which city and category carry the revenue, and what to do next month.

## What was hard

['The dataset has months with missing categories and a few outlier orders; the aggregates have to state what they exclude instead of silently averaging it in.', 'The export, the page and the PDF all have to agree, so they read one function rather than three copies of the same query.', 'The app recomputes per request, so the work per request had to stay small enough to serve under load.']

## Result

A dashboard where every figure traces to one function over the same dataset, with an export that matches the page. The measured test count, coverage and response time are on the live /status page.

---

Numbers in this case study come from the status page of the live deployment (`/status`), which is written by
the CI pipeline from the real test, coverage and load runs.
