"""Build the bilingual one-page executive summary PDF (Arabic + English).

One A4 page: Arabic summary (RTL) on top, English summary (LTR) below.
All figures come from analysis_summary.json and are NOT changed here.
Latin letters must never appear inside Arabic-font paragraphs: Noto Sans
Arabic has no Latin glyphs, so filenames/terms are transliterated there.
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
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                Table, TableStyle, HRFlowable)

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

def P(t, style="body", width=78):
    lines = textwrap.wrap(t, width=width, break_long_words=False, break_on_hyphens=False)
    return Paragraph("<br/>".join(ar(l) for l in lines), ST[style])

def PEN(t, style="bodyEN"):
    return Paragraph(t, ST[style])

ST = {
    "title": ParagraphStyle("title", fontName="AR-BLK", fontSize=20, leading=28,
                            alignment=2, spaceAfter=2, textColor=INK),
    "subtitleEN": ParagraphStyle("subtitleEN", fontName="EN-B", fontSize=10.5, leading=15,
                                 alignment=0, textColor=BLUE, spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="AR-B", fontSize=11.5, leading=18,
                         alignment=2, spaceBefore=5, spaceAfter=2, textColor=NAVY,
                         keepWithNext=1),
    "h2EN": ParagraphStyle("h2EN", fontName="EN-B", fontSize=11, leading=16,
                           alignment=0, spaceBefore=5, spaceAfter=2, textColor=NAVY,
                           keepWithNext=1),
    "body": ParagraphStyle("body", fontName="AR", fontSize=10.5, leading=17.5,
                           alignment=2, spaceAfter=3, textColor=INK),
    "bullet": ParagraphStyle("bullet", fontName="AR", fontSize=10.5, leading=17.5,
                             alignment=2, spaceAfter=1, rightIndent=10, textColor=INK),
    "bodyEN": ParagraphStyle("bodyEN", fontName="EN", fontSize=9.5, leading=14,
                             alignment=0, spaceAfter=3, textColor=INK),
    "bulletEN": ParagraphStyle("bulletEN", fontName="EN", fontSize=9.5, leading=14,
                               alignment=0, spaceAfter=1, leftIndent=10, textColor=INK),
    "kpiV": ParagraphStyle("kpiV", fontName="EN-B", fontSize=13.5, leading=17,
                           alignment=1, textColor=NAVY, spaceAfter=1),
    "kpiL": ParagraphStyle("kpiL", fontName="AR", fontSize=9.5, leading=14,
                           alignment=1, textColor=MUTED),
    "foot": ParagraphStyle("foot", fontName="AR", fontSize=9, leading=14,
                           alignment=2, textColor=MUTED),
    "footEN": ParagraphStyle("footEN", fontName="EN", fontSize=8.5, leading=12,
                             alignment=0, textColor=MUTED),
}

def kpi_grid(cells):
    rows = []
    for i in range(0, len(cells), 3):
        chunk = cells[i:i + 3]
        row = []
        for value, label in chunk:
            row.append([Paragraph(value, ST["kpiV"]), Paragraph(ar(label), ST["kpiL"])])
        while len(row) < 3:
            row.append("")
        rows.append(row)
    t = Table(rows, colWidths=[6.07 * cm, 6.07 * cm, 6.07 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 1, GRID),
        ("INNERGRID", (0, 0), (-1, -1), .5, colors.HexColor("#dbeafe")),
        ("LINEABOVE", (0, 0), (-1, 0), 2.5, TEAL),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t

fmt = lambda v: f"{v:,.2f}"
fmti = lambda v: f"{v:,.0f}"

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.7)
    canvas.line(doc.leftMargin, 1.1 * cm, A4[0] - doc.rightMargin, 1.1 * cm)
    canvas.setFont("AR", 8.5)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(A4[0] - doc.rightMargin, 0.7 * cm,
                           ar("متجر نور — 2025  •  بيانات اصطناعية لأغراض العرض والتعلم"))
    canvas.setFont("EN", 8.5)
    canvas.drawString(doc.leftMargin, 0.7 * cm, "Noor Store — Sales Analysis 2025")
    canvas.restoreState()

story = []
story.append(Paragraph(ar("ملخص تنفيذي — تحليل مبيعات متجر نور 2025"), ST["title"]))
story.append(Paragraph("Executive Summary &nbsp;•&nbsp; Noor Store Sales Analysis 2025", ST["subtitleEN"]))
story.append(HRFlowable(width="100%", thickness=2.5, color=TEAL, spaceBefore=4, spaceAfter=6))

# ---------- Arabic ----------
story.append(P("حلّل هذا المشروع سنة كاملة من مبيعات متجر نور خلال 2025: توليد بيانات تحاكي "
               "الواقع، تنظيفها (من 2,435 إلى 2,388 طلبا)، ثم تحليل الإيراد والفئات والمنتجات "
               "والمدن والدفع وسلوك العملاء."))
story.append(Spacer(1, 2))
story.append(kpi_grid([
    (f"{fmti(K['total_revenue_egp'])} EGP", "إجمالي الإيراد"),
    (fmti(K["delivered_orders"]), "طلب موصّل"),
    (f"{fmti(K['aov_egp'])} EGP", "متوسط قيمة الطلب"),
    (fmti(K["unique_customers"]), "عميل"),
    (f"{K['repeat_rate_pct']}٪", "عملاء متكررون"),
    (f"{fmti(K['best_month_revenue'])} EGP", "إيراد نوفمبر — أفضل شهر"),
]))
story.append(P("أبرز النتائج", "h2"))
for b in [
    "الأدوات المنزلية والمطبخ محرك النمو: نحو 30٪ من الإيراد وأعلى متوسط طلب (2,059 جنيه).",
    "المبيعات موسمية: نوفمبر وحده 11.1٪ من إيراد السنة، والنصف الثاني نما 13.9٪ عن الأول.",
    "الولاء عالٍ (70.4٪ اشتروا أكثر من مرة)، لكن القاهرة 33.9٪ والدفع عند الاستلام 42.6٪.",
]:
    story.append(P("•  " + b, "bullet"))
story.append(P("التوصيات الست", "h2"))
for b in [
    "ركّز المخزون والعروض على الأدوات المنزلية والمطبخ.",
    "جهّز حملة قوية في نوفمبر وديسمبر كل سنة.",
    "شجّع الدفع بالبطاقة والمحافظ الإلكترونية بدل الدفع عند الاستلام.",
    "أطلق برنامج ولاء للعملاء المتكررين (70.4٪).",
    "وسّع التوصيل والتسويق خارج القاهرة الكبرى والإسكندرية.",
    "راجع أسباب المرتجعات (5.5٪) والإلغاء (6.1٪).",
]:
    story.append(P("•  " + b, "bullet"))

# ---------- Divider + English ----------
story.append(Spacer(1, 4))
story.append(HRFlowable(width="100%", thickness=1, color=GRID, spaceBefore=2, spaceAfter=2))
story.append(Paragraph("What was done", ST["h2EN"]))
story.append(PEN("A full year of sales (2025) for Noor Store, a fictional Egyptian e-commerce store, "
                 "analysed end to end: realistic data generated from scratch, cleaned "
                 "(2,435 &#8594; 2,388 orders), then analysed across revenue, orders, categories, "
                 "products, cities, payments and customers."))
story.append(PEN("<b>Headline numbers:</b> revenue <b>2,864,706 EGP</b> from <b>2,112</b> delivered orders; "
                 "average order value <b>1,356 EGP</b>; <b>768</b> customers; <b>70.4%</b> repeat customers; "
                 "best month <b>November 2025 (317,220 EGP, 11.1%)</b>; top category <b>Home &amp; Kitchen "
                 "(~30%)</b>; top product <b>Air Fryer</b>; Cairo <b>33.9%</b>; cash on delivery <b>42.6%</b>."))
story.append(Paragraph("Key findings", ST["h2EN"]))
for b in [
    "Home &amp; Kitchen drives growth: ~30% of revenue and the highest average order (2,059 EGP).",
    "Sales are seasonal: November alone is 11.1% of the year; H2 grew 13.9% vs H1.",
    "Loyalty is high (70.4% repeat), but sales concentrate in Cairo and cash on delivery.",
]:
    story.append(PEN("&#8226;&nbsp;&nbsp;" + b, "bulletEN"))
story.append(Paragraph("Recommendations", ST["h2EN"]))
recs_en = [
    "Prioritise Home &amp; Kitchen stock and offers.",
    "Plan a big November&#8211;December campaign every year.",
    "Incentivise card and wallet payments over cash on delivery.",
    "Launch a loyalty programme for repeat customers (70.4%).",
    "Expand delivery and marketing beyond Greater Cairo and Alexandria.",
    "Investigate returns (5.5%) and cancellations (6.1%).",
]
rec_cells = []
for i in (0, 3):
    chunk = recs_en[i:i + 3]
    rec_cells.append(Paragraph("<br/>".join("&#8226;&nbsp;&nbsp;" + b for b in chunk),
                               ST["bulletEN"]))
rec_table = Table([rec_cells], colWidths=[9.1 * cm, 9.1 * cm])
rec_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
]))
story.append(rec_table)

doc = SimpleDocTemplate(str(BASE / "executive-summary-ar-en.pdf"), pagesize=A4,
                        rightMargin=1.4 * cm, leftMargin=1.4 * cm,
                        topMargin=1.15 * cm, bottomMargin=1.15 * cm,
                        title="Executive Summary — Noor Store Sales Analysis 2025",
                        author="Noor Store Sales Analysis")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("ONE-PAGER OK")
