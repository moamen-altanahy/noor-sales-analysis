"""Build a polished, static Arabic HTML dashboard from analysis_summary.json.

Final presentation-ready version: gradient header, KPI cards with context
lines, a 60-second takeaway strip, captioned chart cards, numbered
recommendation cards. All figures come from analysis_summary.json and are
NOT changed here. Charts stay embedded as base64 so the file is
self-contained (open in any browser, no internet needed).
"""
import base64
import json
from pathlib import Path

BASE = Path.home() / "workspace" / "your_files" / "ecommerce-sales-analysis"
S = json.loads((BASE / "analysis_summary.json").read_text(encoding="utf-8"))
K = S["kpis"]
fmt = lambda v: f"{v:,.0f}"

def b64(name):
    return base64.b64encode((BASE / "charts" / name).read_bytes()).decode()

monthly_rows = "".join(
    f"<tr><td>{m['month']}</td><td>{fmt(m['revenue'])} ج.م</td><td>{m['orders']}</td>"
    f"<td>{m['mom_growth_pct']:+.1f}%</td></tr>" for m in S["monthly"])
cat_rows = "".join(
    f"<tr><td>{c['category']}</td><td>{fmt(c['revenue'])} ج.م</td><td>{c['share_pct']:.1f}%</td>"
    f"<td>{fmt(S['category_aov'][c['category']])} ج.م</td></tr>" for c in S["category"])
prod_rows = "".join(
    f"<tr><td>{p['product']}</td><td>{p['category']}</td><td>{fmt(p['revenue'])} ج.م</td>"
    f"<td>{p['units_sold']}</td></tr>" for p in S["top_products"])
city_rows = "".join(
    f"<tr><td>{c['city']}</td><td>{fmt(c['revenue'])} ج.م</td><td>{c['orders']}</td></tr>"
    for c in S["cities"][:8])

html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>لوحة تحكم مبيعات متجر نور — 2025</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#f1f5f9;color:#0f172a;margin:0}}
header{{background:linear-gradient(120deg,#1e3a8a 0%,#1e40af 55%,#0d9488 100%);color:#fff;padding:34px 24px 30px}}
.head-in{{max-width:1100px;margin:0 auto}}
header h1{{margin:0;font-size:28px;line-height:1.35}}
header .en{{font-size:12px;letter-spacing:2.5px;opacity:.75;font-weight:700;margin-bottom:8px}}
header p{{margin:10px 0 0;opacity:.92;font-size:15px;line-height:1.7}}
.chips{{margin-top:14px;display:flex;flex-wrap:wrap;gap:8px}}
.chip{{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);border-radius:999px;
  padding:5px 12px;font-size:12.5px}}
main{{max-width:1100px;margin:0 auto;padding:24px 16px 48px}}
.strip{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-bottom:24px}}
.take{{background:#fff;border-right:4px solid #0d9488;border-radius:12px;padding:16px 18px;
  box-shadow:0 1px 4px rgba(0,0,0,.08)}}
.take b{{color:#1e40af;display:block;margin-bottom:4px;font-size:15px}}
.take span{{color:#475569;font-size:13.5px;line-height:1.7}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:24px}}
@media(max-width:760px){{.kpis{{grid-template-columns:repeat(2,1fr)}}}}
@media(max-width:480px){{.kpis{{grid-template-columns:1fr}}}}
.kpi{{background:#fff;border-radius:14px;padding:18px;box-shadow:0 1px 4px rgba(0,0,0,.08);
  border-top:4px solid #1e40af}}
.kpi.teal{{border-top-color:#0d9488}} .kpi.teal .v{{color:#0f766e}}
.kpi .v{{font-size:25px;font-weight:800;color:#1e40af;line-height:1.2}}
.kpi .l{{color:#334155;font-size:14px;font-weight:700;margin-top:6px}}
.kpi .s{{color:#64748b;font-size:12.5px;margin-top:3px;line-height:1.6}}
.card{{background:#fff;border-radius:14px;padding:20px;box-shadow:0 1px 4px rgba(0,0,0,.08);margin-bottom:20px}}
.card h2{{margin:0 0 4px;font-size:18px;color:#1e40af}}
.card .cap{{color:#64748b;font-size:13px;margin:0 0 14px;line-height:1.7}}
.card img{{width:100%;border-radius:8px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:20px}} @media(max-width:760px){{.grid2{{grid-template-columns:1fr}}}}
table{{width:100%;border-collapse:collapse;font-size:14px}} th,td{{padding:9px 10px;border-bottom:1px solid #e2e8f0;text-align:right}}
th{{background:#eff6ff;color:#1e40af}} tr:hover td{{background:#f8fafc}}
.recs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
.rec{{background:#fff;border-radius:12px;padding:16px 18px;box-shadow:0 1px 4px rgba(0,0,0,.08);
  display:flex;gap:12px;align-items:flex-start}}
.rec .n{{flex:0 0 30px;height:30px;border-radius:50%;background:#1e40af;color:#fff;font-weight:800;
  display:flex;align-items:center;justify-content:center;font-size:15px}}
.rec p{{margin:2px 0 0;line-height:1.8;font-size:14.5px}}
.foot{{color:#64748b;font-size:13px;text-align:center;margin-top:8px;line-height:1.9}}
.sec{{margin:26px 0 12px;font-size:19px;color:#1e3a8a;border-bottom:2px solid #bfdbfe;padding-bottom:6px}}
</style></head><body>
<header><div class="head-in">
<div class="en">NOOR STORE &nbsp;•&nbsp; E-COMMERCE SALES ANALYSIS &nbsp;•&nbsp; 2025</div>
<h1>🛒 لوحة تحكم مبيعات متجر نور — 2025</h1>
<p>مشروع تحليل بيانات كامل مبني من الصفر: من توليد البيانات وتنظيفها إلى التحليل والتوصيات.
كل الأرقام محسوبة على الطلبات الموصّلة فقط.</p>
<div class="chips"><span class="chip">📅 يناير – ديسمبر 2025</span>
<span class="chip">🧹 2,435 ← 2,388 طلبا بعد التنظيف</span>
<span class="chip">📊 ملف Excel من 9 أوراق + تقرير PDF</span>
<span class="chip">⚠️ بيانات اصطناعية لأغراض العرض والتعلم</span></div>
</div></header>
<main>
<div class="strip">
<div class="take"><b>⚡ في 60 ثانية</b><span>إيراد السنة <b>2,864,706 ج.م</b> من 2,112 طلبا موصّلا،
بمتوسط 1,356 ج.م للطلب.</span></div>
<div class="take"><b>🏆 محرك النمو</b><span>الأدوات المنزلية والمطبخ: نحو 30% من الإيراد وأعلى
متوسط طلب (2,059 ج.م) — والقلاية الهوائية أعلى منتج.</span></div>
<div class="take"><b>📅 موسم الذروة</b><span>نوفمبر وحده 11.1% من إيراد السنة (317,220 ج.م)،
والنصف الثاني نما 13.9% عن الأول.</span></div>
</div>

<div class="kpis">
<div class="kpi"><div class="v">{fmt(K['total_revenue_egp'])} ج.م</div><div class="l">إجمالي الإيراد</div><div class="s">من 2,112 طلبا موصّلا</div></div>
<div class="kpi"><div class="v">{fmt(K['delivered_orders'])}</div><div class="l">طلب موصّل</div><div class="s">من أصل 2,388 طلبا بعد التنظيف</div></div>
<div class="kpi"><div class="v">{fmt(K['aov_egp'])} ج.م</div><div class="l">متوسط قيمة الطلب</div><div class="s">الأعلى في الأدوات المنزلية: 2,059 ج.م</div></div>
<div class="kpi"><div class="v">{K['unique_customers']}</div><div class="l">عميل</div><div class="s">أفضل عميل أنفق 17,535 ج.م في 10 طلبات</div></div>
<div class="kpi teal"><div class="v">{K['repeat_rate_pct']}%</div><div class="l">عملاء متكررون</div><div class="s">اشتروا أكثر من مرة خلال السنة</div></div>
<div class="kpi teal"><div class="v">2025-11</div><div class="l">أفضل شهر</div><div class="s">{fmt(K['best_month_revenue'])} ج.م — 11.1% من إيراد السنة</div></div>
</div>

<div class="card"><h2>📈 الإيراد الشهري</h2><p class="cap">موسمية واضحة: ذروة نوفمبر (الجمعة السوداء) وأضعف شهر يوليو — والنصف الثاني تفوّق على الأول بنسبة 13.9%.</p><img src="data:image/png;base64,{b64('monthly_revenue.png')}" alt="الإيراد الشهري 2025"></div>
<div class="grid2">
<div class="card"><h2>🏷️ الإيراد حسب الفئة</h2><p class="cap">الأدوات المنزلية والمطبخ في الصدارة بنحو 30%.</p><img src="data:image/png;base64,{b64('category_revenue.png')}" alt="الإيراد حسب الفئة"></div>
<div class="card"><h2>💳 طرق الدفع</h2><p class="cap">الدفع عند الاستلام ما زال الأول بنسبة 42.6%.</p><img src="data:image/png;base64,{b64('payment_mix.png')}" alt="طرق الدفع"></div>
</div>
<div class="grid2">
<div class="card"><h2>🏆 أفضل 10 منتجات</h2><p class="cap">القلاية الهوائية أولا بإيراد 339,168 ج.م.</p><img src="data:image/png;base64,{b64('top_products.png')}" alt="أفضل المنتجات"></div>
<div class="card"><h2>🌍 أفضل المدن</h2><p class="cap">القاهرة وحدها 33.9% — ومع الجيزة والإسكندرية 65.8%.</p><img src="data:image/png;base64,{b64('top_cities.png')}" alt="أفضل المدن"></div>
</div>

<h2 class="sec">🗓️ الأداء الشهري بالتفصيل</h2>
<div class="card"><table><tr><th>الشهر</th><th>الإيراد</th><th>الطلبات</th><th>النمو الشهري</th></tr>{monthly_rows}</table></div>
<h2 class="sec">🏷️ الفئات</h2>
<div class="card"><table><tr><th>الفئة</th><th>الإيراد</th><th>الحصة</th><th>متوسط الطلب</th></tr>{cat_rows}</table></div>
<h2 class="sec">🏆 أفضل المنتجات</h2>
<div class="card"><table><tr><th>المنتج</th><th>الفئة</th><th>الإيراد</th><th>الكمية</th></tr>{prod_rows}</table></div>
<h2 class="sec">🌍 المدن</h2>
<div class="card"><table><tr><th>المدينة</th><th>الإيراد</th><th>الطلبات</th></tr>{city_rows}</table></div>

<h2 class="sec">💡 التوصيات الست</h2>
<div class="recs">
<div class="rec"><div class="n">1</div><p>ركّز المخزون والعروض على الأدوات المنزلية والمطبخ — الأعلى إيرادا وأعلى متوسط طلب.</p></div>
<div class="rec"><div class="n">2</div><p>جهّز حملة قوية في نوفمبر وديسمبر كل سنة: موسم الذروة يصنع أكثر من خمس إيراد السنة.</p></div>
<div class="rec"><div class="n">3</div><p>شجّع الدفع بالبطاقة والمحافظ الإلكترونية لتقليل الاعتماد على الدفع عند الاستلام (42.6%).</p></div>
<div class="rec"><div class="n">4</div><p>أطلق برنامج ولاء للعملاء المتكررين (70.4%) — فهم أساس الإيراد المستقر.</p></div>
<div class="rec"><div class="n">5</div><p>وسّع التوصيل والتسويق خارج القاهرة الكبرى والإسكندرية، فالطلب هناك أقل رغم حجم السوق.</p></div>
<div class="rec"><div class="n">6</div><p>راجع أسباب المرتجعات (5.5%) والإلغاء (6.1%) — خفض كل نقطة مئوية يعني آلاف الجنيهات.</p></div>
</div>
<p class="foot">مشروع تدريبي ببيانات اصطناعية — وليس عملا لعميل حقيقي.<br>
ملفات المشروع: البيانات الخام والنظيفة • ملف Excel من 9 أوراق • تقرير PDF • الملخص التنفيذي •
كود التحليل analysis.py • أُنتج بواسطة Muse</p>
</main></body></html>"""
(BASE / "dashboard.html").write_text(html, encoding="utf-8")

(BASE / "README.md").write_text(
    "# E-commerce Sales Analysis 2025 — Noor Store\n\n"
    "A complete data-analysis project built from scratch (synthetic data that mimics a real "
    "Egyptian e-commerce store).\n\n"
    "## Files\n"
    "- `data/sales_raw.csv` — raw generated data (2,435 rows, with duplicates, missing values, bad quantities)\n"
    "- `data/sales_clean.csv` — cleaned data (2,388 rows)\n"
    "- `E-commerce_Sales_Analysis_2025.xlsx` — 9 sheets: KPIs, monthly, category, products, cities, payment, customers, clean + raw data\n"
    "- `Sales_Analysis_Report_2025.pdf` — full Arabic report with charts, executive summary (Arabic + English) and recommendations\n"
    "- `executive-summary-ar-en.pdf` — bilingual one-page executive summary (Arabic + English)\n"
    "- `dashboard.html` — Arabic KPI dashboard (open in any browser)\n"
    "- `analysis.py` — data generation, cleaning, analysis, charts, Excel export\n"
    "- `report.py` — builds the PDF report\n"
    "- `executive_summary.py` — builds the one-page executive summary PDF\n"
    "- `charts/` — 6 charts (PNG)\n\n"
    "## Key results (delivered orders only)\n"
    f"- Total revenue: {fmt(K['total_revenue_egp'])} EGP, {K['delivered_orders']} orders, "
    f"AOV {fmt(K['aov_egp'])} EGP\n"
    f"- Best month: November 2025 ({fmt(K['best_month_revenue'])} EGP, {K['nov_share_pct']}% of the year)\n"
    f"- Top category: Home & Kitchen (~30% of revenue); top product: Air Fryer\n"
    f"- Repeat purchase rate: {K['repeat_rate_pct']}%, return rate: {K['return_rate_pct']}%\n\n"
    "## Reproduce\n"
    "```bash\npython3 analysis.py   # regenerate data, analysis, charts, Excel\n"
    "python3 report.py     # rebuild the PDF report\n"
    "python3 executive_summary.py  # rebuild the one-page summary\n"
    "```\n",
    encoding="utf-8")
print("DASHBOARD + README OK")
