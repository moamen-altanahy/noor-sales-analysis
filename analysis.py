"""E-commerce Sales Analysis 2025 — from scratch.
Step 1: generate a realistic raw dataset (with real-world messiness),
clean it, analyse it, chart it, and export Excel + summary JSON.
Store: 'Noor Store' — fictional Egyptian e-commerce store.
"""
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
random.seed(42)

BASE = Path.home() / "workspace" / "your_files" / "ecommerce-sales-analysis"
DATA = BASE / "data"
CHARTS = BASE / "charts"
DATA.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- products
CATALOG = {
    "Electronics": [
        ("Wireless Headphones", 1450), ("Smart Watch", 2200), ("Bluetooth Speaker", 950),
        ("Phone Charger 25W", 350), ("Laptop Stand", 600),
    ],
    "Fashion": [
        ("Cotton T-Shirt", 350), ("Denim Jeans", 850), ("Sneakers", 1400),
        ("Hoodie", 750), ("Summer Dress", 900),
    ],
    "Home & Kitchen": [
        ("Air Fryer", 2800), ("Coffee Maker", 1600), ("Bedding Set", 1100),
        ("Cookware Set", 1900), ("LED Lamp", 450),
    ],
    "Beauty": [
        ("Face Serum", 650), ("Perfume 100ml", 1200), ("Hair Dryer", 980),
        ("Makeup Kit", 850), ("Sunscreen SPF50", 420),
    ],
    "Sports": [
        ("Yoga Mat", 550), ("Dumbbell Set", 1300), ("Running Shoes", 1600),
        ("Water Bottle 1L", 280), ("Gym Bag", 620),
    ],
}
PRODUCTS = [(cat, name, price) for cat, items in CATALOG.items() for name, price in items]

CITIES = (["Cairo"] * 35 + ["Giza"] * 18 + ["Alexandria"] * 15 + ["Mansoura"] * 7 +
          ["Tanta"] * 6 + ["Zagazig"] * 5 + ["Assiut"] * 5 + ["Luxor"] * 4 +
          ["Aswan"] * 3 + ["Ismailia"] * 2)
PAYMENTS = ["Cash on Delivery"] * 45 + ["Card"] * 35 + ["Mobile Wallet"] * 20
MONTH_W = {1: .85, 2: .90, 3: 1.05, 4: .95, 5: 1.00, 6: .90,
           7: .85, 8: .90, 9: 1.00, 10: 1.05, 11: 1.35, 12: 1.30}

# ---------------------------------------------------------------- generate raw
n_orders = 2400
customers = [f"CUST-{i:04d}" for i in range(1, 901)]
# repeat buyers: 30% of customers generate extra orders
cust_pool = customers + random.choices(customers, k=700)

rows = []
for i in range(n_orders):
    month = rng.choice(list(MONTH_W), p=np.array(list(MONTH_W.values())) / sum(MONTH_W.values()))
    day = int(rng.integers(1, 29))
    cat, prod, base = PRODUCTS[int(rng.integers(0, len(PRODUCTS)))]
    qty = int(rng.choice([1, 1, 1, 2, 2, 3], p=[.45, .2, .1, .12, .08, .05]))
    price = round(base * float(rng.uniform(0.92, 1.12)), 2)
    discount = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.15], p=[.55, .15, .1, .08, .07, .05]))
    status = str(rng.choice(["Delivered", "Delivered", "Delivered", "Delivered", "Delivered",
                             "Delivered", "Delivered", "Delivered", "Returned", "Cancelled"],
                            p=[.11] * 8 + [.06, .06]))
    rows.append({
        "order_id": f"ORD-{10000 + i}",
        "order_date": f"2025-{month:02d}-{day:02d}",
        "customer_id": random.choice(cust_pool),
        "product": prod,
        "category": cat if rng.random() > 0.03 else cat.lower(),   # messy casing
        "quantity": qty,
        "unit_price_egp": price,
        "discount_pct": discount,
        "city": random.choice(CITIES),
        "payment_method": random.choice(PAYMENTS),
        "status": status,
    })

raw = pd.DataFrame(rows)
# inject real-world messiness
raw.loc[raw.sample(30, random_state=1).index, "city"] = None            # missing city
raw.loc[raw.sample(25, random_state=2).index, "payment_method"] = None  # missing payment
raw.loc[raw.sample(12, random_state=3).index, "quantity"] = -1          # bad quantity
raw = pd.concat([raw, raw.sample(35, random_state=4)], ignore_index=True)  # duplicates
raw = raw.sample(frac=1, random_state=5).reset_index(drop=True)
raw.to_csv(DATA / "sales_raw.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- clean
clean = raw.copy()
n_raw = len(clean)
clean = clean.drop_duplicates(subset=["order_id", "product", "order_date"], keep="first")
n_dupes = n_raw - len(clean)
clean["category"] = clean["category"].str.title()
clean = clean[clean["quantity"] > 0]
n_bad_qty = n_raw - n_dupes - len(clean)
clean["city"] = clean["city"].fillna("Unknown")
clean["payment_method"] = clean["payment_method"].fillna("Unknown")
clean["order_date"] = pd.to_datetime(clean["order_date"])
clean["revenue_egp"] = clean["quantity"] * clean["unit_price_egp"] * (1 - clean["discount_pct"])
clean["month"] = clean["order_date"].dt.to_period("M").astype(str)
clean = clean.sort_values("order_date").reset_index(drop=True)
clean.to_csv(DATA / "sales_clean.csv", index=False, encoding="utf-8-sig")

delivered = clean[clean["status"] == "Delivered"].copy()

# ---------------------------------------------------------------- KPIs
total_revenue = float(delivered["revenue_egp"].sum())
total_orders = int(len(delivered))
aov = float(delivered.groupby("order_id")["revenue_egp"].sum().mean())
unique_customers = int(delivered["customer_id"].nunique())
orders_per_cust = delivered.groupby("customer_id").size()
repeat_rate = float((orders_per_cust > 1).mean() * 100)
return_rate = float((clean["status"] == "Returned").mean() * 100)
cancel_rate = float((clean["status"] == "Cancelled").mean() * 100)
avg_discount = float(delivered["discount_pct"].mean() * 100)

monthly = (delivered.groupby("month")["revenue_egp"].agg(["sum", "count"])
           .rename(columns={"sum": "revenue", "count": "orders"}).reset_index())
monthly["mom_growth_pct"] = monthly["revenue"].pct_change().fillna(0) * 100
best_month = monthly.loc[monthly["revenue"].idxmax()]
nov_rev = float(monthly.loc[monthly["month"] == "2025-11", "revenue"].iloc[0])
nov_share = nov_rev / total_revenue * 100
h2 = float(monthly[monthly["month"] >= "2025-07"]["revenue"].sum())
h1 = float(monthly[monthly["month"] < "2025-07"]["revenue"].sum())

category = (delivered.groupby("category")["revenue_egp"].agg(["sum", "count"])
            .rename(columns={"sum": "revenue", "count": "lines"}).reset_index())
category["share_pct"] = category["revenue"] / total_revenue * 100
category = category.sort_values("revenue", ascending=False)
cat_aov = delivered.groupby("category").apply(
    lambda d: d.groupby("order_id")["revenue_egp"].sum().mean())

top_products = (delivered.groupby(["product", "category"])["revenue_egp"]
                .agg(["sum", "count"]).rename(columns={"sum": "revenue", "count": "units_sold"})
                .reset_index().sort_values("revenue", ascending=False).head(10))
top_products["units_sold"] = delivered.groupby("product")["quantity"].sum().reindex(
    top_products["product"]).values

cities = (delivered.groupby("city")["revenue_egp"].agg(["sum", "count"])
          .rename(columns={"sum": "revenue", "count": "orders"}).reset_index()
          .sort_values("revenue", ascending=False))
payments = (delivered.groupby("payment_method")["revenue_egp"].agg(["sum", "count"])
            .rename(columns={"sum": "revenue", "count": "orders"}).reset_index())
payments["share_pct"] = payments["revenue"] / total_revenue * 100

top_customers = (delivered.groupby("customer_id")["revenue_egp"].agg(["sum", "count"])
                 .rename(columns={"sum": "total_spent", "count": "orders"})
                 .reset_index().sort_values("total_spent", ascending=False).head(10))

summary = {
    "kpis": {"total_revenue_egp": round(total_revenue, 2), "delivered_orders": total_orders,
             "aov_egp": round(aov, 2), "unique_customers": unique_customers,
             "repeat_rate_pct": round(repeat_rate, 1), "return_rate_pct": round(return_rate, 1),
             "cancel_rate_pct": round(cancel_rate, 1), "avg_discount_pct": round(avg_discount, 1),
             "clean_rows": int(len(clean)), "raw_rows": int(n_raw),
             "duplicates_removed": int(n_dupes), "bad_qty_removed": int(n_bad_qty),
             "h1_revenue": round(h1, 2), "h2_revenue": round(h2, 2),
             "h2_vs_h1_growth_pct": round((h2 - h1) / h1 * 100, 1),
             "best_month": best_month["month"], "best_month_revenue": round(float(best_month["revenue"]), 2),
             "nov_share_pct": round(nov_share, 1)},
    "monthly": monthly.round(2).to_dict("records"),
    "category": category.round(2).to_dict("records"),
    "category_aov": {k: round(float(v), 2) for k, v in cat_aov.items()},
    "top_products": top_products.round(2).to_dict("records"),
    "cities": cities.round(2).to_dict("records"),
    "payments": payments.round(2).to_dict("records"),
    "top_customers": top_customers.round(2).to_dict("records"),
}
(BASE / "analysis_summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------------------------------------------------------- charts
plt.rcParams.update({"font.size": 11, "figure.dpi": 150})
C = {"Electronics": "#2563eb", "Fashion": "#db2777", "Home & Kitchen": "#059669",
     "Beauty": "#d97706", "Sports": "#7c3aed"}

fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(monthly["month"], monthly["revenue"] / 1000, marker="o", color="#2563eb", lw=2.5)
ax.fill_between(monthly["month"], monthly["revenue"] / 1000, alpha=.12, color="#2563eb")
ax.set_title("Monthly Revenue 2025 (thousand EGP)", fontsize=13, weight="bold")
ax.set_ylabel("Revenue (k EGP)"); ax.grid(axis="y", alpha=.3)
plt.xticks(rotation=35, ha="right"); plt.tight_layout()
plt.savefig(CHARTS / "monthly_revenue.png"); plt.close()

fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.barh(category["category"], category["revenue"] / 1000,
               color=[C[c] for c in category["category"]])
ax.set_title("Revenue by Category (thousand EGP)", fontsize=13, weight="bold")
ax.set_xlabel("Revenue (k EGP)"); ax.grid(axis="x", alpha=.3)
ax.set_xlim(0, (category["revenue"] / 1000).max() * 1.18)
for b, v in zip(bars, category["revenue"] / 1000):
    ax.text(v + 2, b.get_y() + b.get_height() / 2, f"{v:,.0f}k", va="center")
ax.invert_yaxis(); plt.tight_layout()
plt.savefig(CHARTS / "category_revenue.png"); plt.close()

fig, ax = plt.subplots(figsize=(9, 4.6))
tp = top_products.iloc[::-1]
ax.barh(tp["product"], tp["revenue"] / 1000, color="#0ea5e9")
ax.set_title("Top 10 Products by Revenue (thousand EGP)", fontsize=13, weight="bold")
ax.set_xlabel("Revenue (k EGP)"); ax.grid(axis="x", alpha=.3)
plt.tight_layout(); plt.savefig(CHARTS / "top_products.png"); plt.close()

fig, ax = plt.subplots(figsize=(7, 4.6))
ax.pie(payments["revenue"], labels=payments["payment_method"], autopct="%1.1f%%",
       colors=["#2563eb", "#f59e0b", "#10b981"], startangle=90,
       wedgeprops={"width": .45})
ax.set_title("Revenue Share by Payment Method", fontsize=13, weight="bold")
plt.tight_layout(); plt.savefig(CHARTS / "payment_mix.png"); plt.close()

fig, ax = plt.subplots(figsize=(9, 4.6))
top_c = cities.head(8).iloc[::-1]
ax.barh(top_c["city"], top_c["revenue"] / 1000, color="#8b5cf6")
ax.set_title("Top 8 Cities by Revenue (thousand EGP)", fontsize=13, weight="bold")
ax.set_xlabel("Revenue (k EGP)"); ax.grid(axis="x", alpha=.3)
plt.tight_layout(); plt.savefig(CHARTS / "top_cities.png"); plt.close()

fig, ax = plt.subplots(figsize=(10, 4.6))
ax.bar(monthly["month"], monthly["orders"], color="#14b8a6")
ax.set_title("Delivered Orders per Month — 2025", fontsize=13, weight="bold")
ax.set_ylabel("Orders"); ax.grid(axis="y", alpha=.3)
plt.xticks(rotation=35, ha="right"); plt.tight_layout()
plt.savefig(CHARTS / "monthly_orders.png"); plt.close()

# ---------------------------------------------------------------- Excel
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

wb_path = BASE / "E-commerce_Sales_Analysis_2025.xlsx"
with pd.ExcelWriter(wb_path, engine="openpyxl") as w:
    pd.DataFrame([{
        "Metric": "Total Revenue (EGP, delivered orders)", "Value": round(total_revenue, 2)},
        {"Metric": "Delivered Orders", "Value": total_orders},
        {"Metric": "Average Order Value (EGP)", "Value": round(aov, 2)},
        {"Metric": "Unique Customers", "Value": unique_customers},
        {"Metric": "Repeat Purchase Rate (%)", "Value": round(repeat_rate, 1)},
        {"Metric": "Return Rate (%)", "Value": round(return_rate, 1)},
        {"Metric": "Cancellation Rate (%)", "Value": round(cancel_rate, 1)},
        {"Metric": "Best Month", "Value": best_month["month"]},
        {"Metric": "Best Month Revenue (EGP)", "Value": round(float(best_month["revenue"]), 2)},
        {"Metric": "H2 vs H1 Growth (%)", "Value": round((h2 - h1) / h1 * 100, 1)},
    ]).to_excel(w, sheet_name="Summary_KPIs", index=False)
    monthly.to_excel(w, sheet_name="Monthly", index=False)
    category.to_excel(w, sheet_name="By_Category", index=False)
    top_products.to_excel(w, sheet_name="Top_Products", index=False)
    cities.to_excel(w, sheet_name="By_City", index=False)
    payments.to_excel(w, sheet_name="By_Payment", index=False)
    top_customers.to_excel(w, sheet_name="Top_Customers", index=False)
    clean.to_excel(w, sheet_name="Clean_Data", index=False)
    raw.to_excel(w, sheet_name="Raw_Data", index=False)

from openpyxl import load_workbook
wb = load_workbook(wb_path)
hdr = PatternFill("solid", fgColor="2563EB")
for ws in wb.worksheets:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = hdr
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        wdt = max((len(str(c.value)) for c in col if c.value is not None), default=10)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(wdt + 3, 42)
    ws.freeze_panes = "A2"
wb.save(wb_path)

print("RAW", n_raw, "CLEAN", len(clean), "dupes", n_dupes, "bad_qty", n_bad_qty)
print("REVENUE", round(total_revenue, 2), "ORDERS", total_orders, "AOV", round(aov, 2))
print("CUSTOMERS", unique_customers, "REPEAT%", round(repeat_rate, 1))
print("BEST", best_month["month"], round(float(best_month["revenue"]), 2))
print("CATEGORY\n", category.to_string(index=False))
print("TOP PRODUCT", top_products.iloc[0]["product"], round(float(top_products.iloc[0]["revenue"]), 2))
print("TOP CITY", cities.iloc[0]["city"], round(float(cities.iloc[0]["revenue"]), 2))
print("PAYMENTS\n", payments.to_string(index=False))
print("H2 vs H1 %", round((h2 - h1) / h1 * 100, 1))
