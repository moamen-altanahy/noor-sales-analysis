"""Build the polished Arabic PDF report from analysis_summary.json + charts.

Final presentation-ready version: Noto Sans Arabic (Black headings, Regular
body) for a clear, readable look; executive summary (Arabic + English) up
front; KPI cards; captioned charts; page footer. All figures come from
analysis_summary.json and are NOT changed here.
"""
import json
import textwrap
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, HRFlowable, KeepTogether)

BASE = Path.home() / "workspace" / "your_files" / "ecommerce-sales-analysis"
S = json.loads((BASE / "analysis_summary.json").read_text(encoding="utf-8"))
K = S["kpis"]

FONT_DIR = "/usr/share/fonts/truetype/noto"
pdfmetrics.registerFont(TTFont("AR", f"{FONT_DIR}/NotoSansArabic-Regular.ttf"))
pdfmetrics.registerFont(TTFont("AR-B", f"{FONT_DIR}/NotoSansArabic-Bold.ttf"))
pdfmetrics.registerFont(TTFont("AR-BLK", f"{FONT_DIR}/NotoSansArabic-Black.ttf"))
pdfmetrics.registerFont(TTFont("EN", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("EN-B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

NAVY = colors.HexColor("#1e3a8a")
BLUE = colors.HexColor("#1e40af")
TEAL = colors.HexColor("#0d9488")
LIGHT = colors.HexColor("#eff6ff")
INK = colors.HexColor("#0f172a")
MUTED = colors.HexColor("#64748b")
GRID = colors.HexColor("#bfdbfe")

def ar(t: str) -> str:
    return get_display(arabic_reshaper.reshape(t))

def P(t, style="body", width=70):
    # Wrap the LOGICAL text first, then shape each line separately.
    # (Shaping the whole paragraph at once reverses the visual line order.)
    lines = textwrap.wrap(t, width=width, break_long_words=False, break_on_hyphens=False)
    return Paragraph("<br/>".join(ar(l) for l in lines), ST[style])

def PEN(t, style="bodyEN"):
    return Paragraph(t, ST[style])

ST = {
    "eyebrow": ParagraphStyle("eyebrow", fontName="EN-B", fontSize=9, leading=13,
                              alignment=2, textColor=TEAL, spaceAfter=10),
    "title": ParagraphStyle("title", fontName="AR-BLK", fontSize=27, leading=38,
                            alignment=2, spaceAfter=4, textColor=INK),
    "subtitle": ParagraphStyle("subtitle", fontName="AR-B", fontSize=14, leading=22,
                               alignment=2, textColor=BLUE, spaceAfter=6),
    "meta": ParagraphStyle("meta", fontName="AR", fontSize=10.5, leading=18,
                           alignment=2, textColor=MUTED, spaceAfter=4),
    "h1": ParagraphStyle("h1", fontName="AR-BLK", fontSize=15, leading=24,
                         alignment=2, spaceBefore=16, spaceAfter=8,
                         textColor=NAVY, backColor=LIGHT,
                         borderPadding=(5, 8, 5), keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="AR-B", fontSize=12.5, leading=21,
                         alignment=2, spaceBefore=10, spaceAfter=4, textColor=BLUE,
                         keepWithNext=1),
    "body": ParagraphStyle("body", fontName="AR", fontSize=11.5, leading=21,
                           alignment=2, spaceAfter=6, textColor=INK),
    "bullet": ParagraphStyle("bullet", fontName="AR", fontSize=11.5, leading=21,
                             alignment=2, spaceAfter=4, rightIndent=12, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="AR", fontSize=11, leading=16, alignment=2),
    "cellEN": ParagraphStyle("cellEN", fontName="EN", fontSize=10.5, leading=15, alignment=1),
    "cellH": ParagraphStyle("cellH", fontName="AR-B", fontSize=11, leading=16,
                            alignment=1, textColor=colors.white),
    "cellHN": ParagraphStyle("cellHN", fontName="EN-B", fontSize=10.5, leading=15,
                             alignment=1, textColor=colors.white),
    "note": ParagraphStyle("note", fontName="AR", fontSize=10, leading=17,
                           alignment=2, textColor=MUTED),
    "cap": ParagraphStyle("cap", fontName="AR", fontSize=10, leading=16,
                          alignment=1, textColor=MUTED, spaceBefore=4, spaceAfter=10),
    "kpiV": ParagraphStyle("kpiV", fontName="EN-B", fontSize=15, leading=19,
                           alignment=1, textColor=NAVY, spaceAfter=2),
    "kpiL": ParagraphStyle("kpiL", fontName="AR", fontSize=10, leading=15,
                           alignment=1, textColor=MUTED),
    "h1EN": ParagraphStyle("h1EN", fontName="EN-B", fontSize=14, leading=20,
                           alignment=0, spaceBefore=16, spaceAfter=6,
                           textColor=NAVY, backColor=LIGHT,
                           borderPadding=(5, 8, 5), keepWithNext=1),
    "bodyEN": ParagraphStyle("bodyEN", fontName="EN", fontSize=10.5, leading=16,
                             alignment=0, spaceAfter=6, textColor=INK),
    "bulletEN": ParagraphStyle("bulletEN", fontName="EN", fontSize=10.5, leading=16,
                               alignment=0, spaceAfter=3, leftIndent=12, textColor=INK),
}

def table(headers, rows, widths, header_en=False):
    hdr_style = ST["cellHN"] if header_en else ST["cellH"]
    data = [[Paragraph(h, hdr_style) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), ST["cellEN"] if isinstance(c, (int, float)) or
                               (isinstance(c, str) and c and all(ord(ch) < 128 for ch in c))
                               else ST["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), .5, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t

def kpi_grid(cells):
    """cells: list of (value_str, arabic_label). Rendered 3 per row."""
    rows = []
    for i in range(0, len(cells), 3):
        chunk = cells[i:i + 3]
        row = []
        for value, label in chunk:
            row.append([Paragraph(value, ST["kpiV"]), Paragraph(ar(label), ST["kpiL"])])
        while len(row) < 3:
            row.append("")
        rows.append(row)
    t = Table(rows, colWidths=[5.8 * cm, 5.8 * cm, 5.8 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 1, GRID),
        ("INNERGRID", (0, 0), (-1, -1), .5, colors.HexColor("#dbeafe")),
        ("LINEABOVE", (0, 0), (-1, 0), 2.5, TEAL),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t

def img(name, caption, w=16 * cm):
    return [Image(str(BASE / "charts" / name), width=w, height=w * 0.46),
            Paragraph(ar(caption), ST["cap"])]

fmt = lambda v: f"{v:,.2f}"
fmti = lambda v: f"{v:,.0f}"

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.7)
    canvas.line(doc.leftMargin, 1.15 * cm, A4[0] - doc.rightMargin, 1.15 * cm)
    canvas.setFont("AR", 8.5)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(A4[0] - doc.rightMargin, 0.75 * cm,
                           ar("متجر نور — تحليل مبيعات 2025  •  بيانات اصطناعية لأغراض العرض والتعلم"))
    canvas.setFont("EN", 8.5)
    canvas.drawString(doc.leftMargin, 0.75 * cm, f"Page {doc.page}")
    canvas.restoreState()

story = []
# ---------- Cover ----------
story.append(Paragraph("NOOR STORE &nbsp;•&nbsp; E-COMMERCE SALES ANALYSIS &nbsp;•&nbsp; 2025", ST["eyebrow"]))
story.append(Paragraph(ar("تحليل مبيعات متجر إلكتروني"), ST["title"]))
story.append(Paragraph(ar("متجر نور — السنة المالية 2025"), ST["subtitle"]))
story.append(HRFlowable(width="100%", thickness=2.5, color=TEAL, spaceBefore=6, spaceAfter=12))
story.append(P("تقرير تحليلي كامل مبني من الصفر: توليد بيانات واقعية، تنظيفها، تحليلها، "
               "واستخلاص أهم الملاحظات والتوصيات. يغطي التقرير كل طلبات المتجر خلال عام 2025."))
story.append(P("البيانات اصطناعية لأغراض العرض والتعلم، لكنها تحاكي أنماط متجر إلكتروني حقيقي "
               "في مصر: موسمية رمضان والجمعة السوداء، والدفع عند الاستلام، وتركيز المبيعات في القاهرة والجيزة."))
story.append(P("يغطي: يناير – ديسمبر 2025  •  2,388 طلبا بعد التنظيف  •  ملف إكسل من 9 أوراق  •  6 رسوم بيانية",
               "meta", width=76))

# ---------- Executive summary (Arabic) ----------
story.append(Paragraph(ar("الملخص التنفيذي"), ST["h1"]))
story.append(P("حلّل هذا المشروع سنة كاملة من مبيعات متجر نور الإلكتروني خلال 2025. بدأ العمل "
               "بتوليد بيانات تحاكي الواقع، ثم تنظيفها من التكرار والأخطاء، ثم تحليل الإيراد "
               "والطلبات والفئات والمنتجات والمدن وطرق الدفع وسلوك العملاء، وانتهى بست توصيات "
               "عملية قابلة للتنفيذ. كل الأرقام التالية محسوبة على الطلبات الموصّلة فقط."))
story.append(Spacer(1, 4))
story.append(kpi_grid([
    (f"{fmti(K['total_revenue_egp'])} EGP", "إجمالي الإيراد"),
    (fmti(K["delivered_orders"]), "طلب موصّل"),
    (f"{fmti(K['aov_egp'])} EGP", "متوسط قيمة الطلب"),
    (fmti(K["unique_customers"]), "عميل"),
    (f"{K['repeat_rate_pct']}٪", "عملاء متكررون"),
    (f"{fmti(K['best_month_revenue'])} EGP", "إيراد نوفمبر — أفضل شهر"),
]))
story.append(Spacer(1, 6))
story.append(P("أبرز النتائج", "h2"))
for b in [
    "الأدوات المنزلية والمطبخ محرك النمو: نحو 30٪ من الإيراد وأعلى متوسط طلب (2,059 جنيه).",
    "المبيعات موسمية بوضوح: نوفمبر وحده صنع 11.1٪ من إيراد السنة، والنصف الثاني تفوّق على الأول بنسبة نمو 13.9٪.",
    "الولاء عالٍ (70.4٪ اشتروا أكثر من مرة)، لكن القاهرة وحدها 33.9٪ من الإيراد والدفع عند الاستلام 42.6٪.",
]:
    story.append(P("•  " + b, "bullet"))
story.append(P("التوصيات الست", "h2"))
for b in [
    "ركّز المخزون والعروض على الأدوات المنزلية والمطبخ.",
    "جهّز حملة قوية في نوفمبر وديسمبر كل سنة — موسم الذروة.",
    "شجّع الدفع بالبطاقة والمحافظ الإلكترونية لتقليل الاعتماد على الدفع عند الاستلام.",
    "أطلق برنامج ولاء للعملاء المتكررين (70.4٪).",
    "وسّع التوصيل والتسويق خارج القاهرة الكبرى والإسكندرية.",
    "راجع أسباب المرتجعات (5.5٪) والإلغاء (6.1٪) — كل نقطة مئوية توفّر آلاف الجنيهات.",
]:
    story.append(P("•  " + b, "bullet"))

# ---------- Executive summary (English) ----------
story.append(Paragraph("Executive Summary", ST["h1EN"]))
story.append(PEN("This project analyses a full year of sales (2025) for Noor Store, a fictional "
                 "Egyptian e-commerce store. Realistic data was generated from scratch, cleaned "
                 "of duplicates and errors, then analysed across revenue, orders, categories, "
                 "products, cities, payment methods and customer behaviour — ending in six "
                 "actionable recommendations. All figures below count delivered orders only."))
story.append(PEN("<b>Headline numbers:</b> revenue <b>2,864,706 EGP</b> from <b>2,112</b> delivered "
                 "orders; average order value <b>1,356 EGP</b>; <b>768</b> customers; "
                 "<b>70.4%</b> repeat customers; best month <b>November 2025 (317,220 EGP, 11.1%)</b>; "
                 "top category <b>Home &amp; Kitchen (~30%)</b>; top product <b>Air Fryer</b>."))
story.append(PEN("<b>Key findings:</b> Home &amp; Kitchen drives growth (highest revenue and the "
                 "highest average order, 2,059 EGP); sales are strongly seasonal (November peak, "
                 "H2 +13.9% vs H1); loyalty is high but sales concentrate in Cairo (33.9%) and "
                 "cash on delivery still leads at 42.6%."))
story.append(PEN("<b>Recommendations:</b> (1) prioritise Home &amp; Kitchen stock and offers; "
                 "(2) plan a big November–December campaign every year; (3) incentivise card and "
                 "wallet payments over cash on delivery; (4) launch a loyalty programme for repeat "
                 "customers; (5) expand delivery and marketing beyond Greater Cairo and Alexandria; "
                 "(6) investigate returns (5.5%) and cancellations (6.1%)."))

# ---------- About the data ----------
story.append(Paragraph(ar("نبذة عن البيانات"), ST["h1"]))
story.append(P(f"بدأ المشروع بملف خام فيه {fmti(K['raw_rows'])} سطر طلب. أثناء التنظيف تم حذف "
               f"{K['duplicates_removed']} طلب مكرر و {K['bad_qty_removed']} سطر بكمية غير صحيحة، "
               f"وتوحيد أسماء الفئات، واستكمال المدن وطرق الدفع الناقصة، ليصبح الملف النظيف "
               f"{fmti(K['clean_rows'])} سطر."))
story.append(P("كل الأرقام في هذا التقرير محسوبة على الطلبات التي تم توصيلها فقط، "
               "بينما تظهر المرتجعات والملغاة في مؤشرات الجودة."))

# ---------- KPIs ----------
story.append(Paragraph(ar("المؤشرات الرئيسية"), ST["h1"]))
story.append(table(
    [ar("المؤشر"), ar("القيمة")],
    [[ar("إجمالي الإيراد (جنيه)"), fmt(K["total_revenue_egp"])],
     [ar("عدد الطلبات الموصّلة"), fmti(K["delivered_orders"])],
     [ar("متوسط قيمة الطلب (جنيه)"), fmt(K["aov_egp"])],
     [ar("عدد العملاء"), fmti(K["unique_customers"])],
     [ar("نسبة العملاء المتكررين"), f"{K['repeat_rate_pct']}٪"],
     [ar("نسبة المرتجعات"), f"{K['return_rate_pct']}٪"],
     [ar("نسبة الإلغاء"), f"{K['cancel_rate_pct']}٪"],
     [ar("أفضل شهر"), "2025-11"],
     [ar("إيراد أفضل شهر (جنيه)"), fmt(K["best_month_revenue"])],
     [ar("نمو النصف الثاني مقابل الأول"), f"{K['h2_vs_h1_growth_pct']}٪"]],
    [9 * cm, 7 * cm]))
story.append(Spacer(1, 4))
story.append(Paragraph(ar("جميع الأرقام محسوبة على الطلبات الموصّلة فقط (2,112 طلبا)."), ST["note"]))

# ---------- Monthly ----------
story.append(Paragraph(ar("الاتجاه الشهري"), ST["h1"]))
story.append(P("المبيعات موسمية بوضوح: نوفمبر كان أفضل شهر في السنة بإيراد تجاوز 317 ألف جنيه، "
               "وهو ما يمثل 11.1٪ من إيراد السنة كلها، مدفوعا بعروض الجمعة السوداء. "
               "سبتمبر سجّل أكبر قفزة شهرية بنسبة نمو 33.2٪، بينما كان يوليو أضعف شهر. "
               "النصف الثاني من السنة تفوّق على الأول بنسبة نمو 13.9٪."))
story += img("monthly_revenue.png", "شكل 1: الإيراد الشهري خلال 2025 — ذروة واضحة في نوفمبر.")
story += img("monthly_orders.png", "شكل 2: عدد الطلبات الموصّلة شهريا — يتبع نمط الإيراد نفسه.")

# ---------- Categories ----------
story.append(Paragraph(ar("الفئات"), ST["h1"]))
story.append(P("الأدوات المنزلية والمطبخ تتصدر الإيراد بنسبة 30٪ تقريبا، تليها الإلكترونيات بنسبة 21.1٪. "
               "والأهم أن متوسط قيمة الطلب في الأدوات المنزلية هو الأعلى بين الفئات "
               "(2,059 جنيه)، أي أن عملاء هذه الفئة يشترون سلعا أغلى، بينما الأزياء هي الأقل "
               "في متوسط الطلب (1,058 جنيه) رغم عدد طلباتها الكبير."))
story += img("category_revenue.png", "شكل 3: الإيراد حسب الفئة — الأدوات المنزلية والمطبخ في الصدارة.")
rows = [[c["category"], fmt(c["revenue"]), f"{c['share_pct']:.1f}٪", fmt(S["category_aov"][c["category"]])]
        for c in S["category"]]
story.append(table([ar("الفئة"), ar("الإيراد (جنيه)"), ar("الحصة"), ar("متوسط الطلب (جنيه)")],
                   rows, [5 * cm, 4.5 * cm, 3 * cm, 3.5 * cm]))

# ---------- Products ----------
story.append(Paragraph(ar("أفضل المنتجات"), ST["h1"]))
story.append(P("القلاية الهوائية هي المنتج الأعلى إيرادا في المتجر: 339,168 جنيه من 120 قطعة مباعة، "
               "تليها الساعة الذكية ثم طقم أواني الطهي. ثلاثة من أفضل خمسة منتجات تنتمي لفئة "
               "الأدوات المنزلية والمطبخ، ما يؤكد أن هذه الفئة هي محرك النمو الأول للمتجر."))
story += img("top_products.png", "شكل 4: أفضل 10 منتجات حسب الإيراد.")
rows = [[f"{i+1}. {p['product']}", p["category"], fmt(p["revenue"]), fmti(p["units_sold"])]
        for i, p in enumerate(S["top_products"][:5])]
story.append(table([ar("المنتج"), ar("الفئة"), ar("الإيراد (جنيه)"), ar("الكمية المباعة")],
                   rows, [5.5 * cm, 4 * cm, 3.5 * cm, 3 * cm]))

# ---------- Cities & payments ----------
story.append(Paragraph(ar("المدن وطرق الدفع"), ST["h1"]))
story.append(P("القاهرة وحدها تمثل 33.9٪ من الإيراد، ومع الجيزة والإسكندرية تصل الحصة إلى 65.8٪، "
               "أي أن ثلثي المبيعات يأتي من ثلاث محافظات فقط. الدفع عند الاستلام ما زال الطريقة "
               "الأكثر استخداما بنسبة 42.6٪ من الإيراد، يليه الدفع بالبطاقة بنسبة 35.3٪، "
               "ثم المحافظ الإلكترونية بنسبة 21٪."))
story += img("top_cities.png", "شكل 5: الإيراد حسب المدينة — القاهرة والجيزة والإسكندرية أولا.")
story += img("payment_mix.png", "شكل 6: توزيع طرق الدفع — الدفع عند الاستلام في المقدمة.")

# ---------- Customers ----------
story.append(Paragraph(ar("العملاء"), ST["h1"]))
story.append(P("المتجر خدم 768 عميلا خلال السنة، ونسبة كبيرة منهم عادوا للشراء مرة أخرى: "
               "70.4٪ من العملاء اشتروا أكثر من مرة. أفضل عميل أنفق 17,535 جنيه في 10 طلبات. "
               "هذا الولاء العالي فرصة للتوسع في برامج المكافآت والعروض المخصصة للعملاء المتكررين."))

# ---------- Recommendations ----------
story.append(Paragraph(ar("أهم الملاحظات والتوصيات"), ST["h1"]))
for b in [
    "ركّز المخزون والعروض على الأدوات المنزلية والمطبخ، فهي الأعلى إيرادا وأعلى متوسط طلب.",
    "جهّز حملة قوية في نوفمبر وديسمبر كل سنة: موسم الذروة يصنع أكثر من خمس إيراد السنة.",
    "شجّع الدفع بالبطاقة والمحافظ الإلكترونية لتقليل الاعتماد على الدفع عند الاستلام (42.6٪) وخفض المرتجعات.",
    "أطلق برنامج ولاء للعملاء المتكررين (70.4٪)، فهم أساس الإيراد المستقر.",
    "وسّع التوصيل والتسويق خارج القاهرة الكبرى والإسكندرية، فالطلب هناك أقل رغم حجم السوق.",
    "راجع أسباب المرتجعات (5.5٪) والإلغاء (6.1٪)، فخفض كل نقطة مئوية يعني آلاف الجنيهات.",
]:
    story.append(P("•  " + b, "bullet"))

# ---------- Methodology ----------
story.append(Paragraph(ar("المنهجية والملفات"), ST["h1"]))
story.append(P("تم توليد البيانات بمحاكاة واقعية (موسمية، مدن، طرق دفع، خصومات)، ثم تنظيفها "
               "ببايثون ومكتبة بانداس، وتحليلها وإنتاج الرسوم البيانية بها. كل الأرقام قابلة "
               "لإعادة الحساب من ملف البيانات النظيف المرفق."))
story.append(P("ملفات المشروع: ملف البيانات الخام، ملف البيانات النظيف، ملف إكسل فيه تسع أوراق "
               "(المؤشرات، الشهري، الفئات، المنتجات، المدن، الدفع، العملاء، البيانات النظيفة، "
               "البيانات الخام)، كود التحليل، الرسوم البيانية، ولوحة التحكم.",
               "note"))
story.append(Spacer(1, 8))
story.append(HRFlowable(width="100%", thickness=1, color=GRID, spaceBefore=4, spaceAfter=8))
story.append(P("متجر نور — تحليل مبيعات 2025 • مشروع تدريبي ببيانات اصطناعية، وليس عملا لعميل حقيقي.",
               "note", width=76))

doc = SimpleDocTemplate(str(BASE / "Sales_Analysis_Report_2025.pdf"), pagesize=A4,
                        rightMargin=1.8 * cm, leftMargin=1.8 * cm,
                        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                        title="E-commerce Sales Analysis 2025 — Noor Store",
                        author="Noor Store Sales Analysis")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF OK")
