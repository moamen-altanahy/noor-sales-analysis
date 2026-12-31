# The star schema, exported from the database

Written by `scripts/export_star.py`, which reads the same table the dashboard queries:

    python -m scripts.export_star            # writes data/star/
    python -m scripts.export_star --out /tmp/star

| file | grain | keys |
| --- | --- | --- |
| `fact_sales.csv` | one order line | `date_key` → `dim_date`, `product` → `dim_product`, `city` → `dim_city`, `payment_method` → `dim_payment`, `status` → `dim_status`; carries quantity, unit price, discount and revenue in EGP, plus `gross_egp` and `discount_egp` |
| `dim_date.csv` | one month (`YYYY-MM`) | `date_key`, with its year and month number |
| `dim_product.csv` | one product | `product`, with its category |
| `dim_city.csv` | one city | `city` |
| `dim_payment.csv` | one payment method | `payment_method` |
| `dim_status.csv` | one order status | `status` |

In Power BI: relate `fact_sales` to each dimension on its key. Revenue by month, by city and by
category, the discount the shop gave away, and the returned share all become one pivot against the
same slicers, which is what the dashboard does with SQL.

Counts from the shop's own sales file, not a sample: 2,388 order lines over 12 months, 25 products,
11 cities, 4 payment methods and 3 statuses.
