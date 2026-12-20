# Case study: Noor Store, a year of sales with the working shown

**Live.** https://noor-sales-analysis.vercel.app · **Code.** https://github.com/moamen-altanahy/noor-sales-analysis

Numbers below come from `status.json` (19 December 2026) and from the analysis outputs in the repository.

## The problem

An online store's year usually ends up as a spreadsheet with a pivot table and a screenshot in a slide. Nobody can
tell which rows were dropped, why revenue in one month was high, or whether the repeat-purchase rate was measured
on orders or on customers. The analysis is only worth something if the cleaning is visible and the same numbers
appear in the report, the workbook and the app.

## What was built

A full year's analysis for one Egyptian store: 2,435 raw order rows cleaned to 2,388, with the 47 dropped rows
accounted for. Delivered orders (2,112) give 2,864,706 EGP in revenue, an average order of 1,356 EGP, a best month
of November 2025 at 317,220 EGP (11.1% of the year), Home & Kitchen at about 30% of revenue, the air fryer as the
top product, a repeat-purchase rate of 70.4% and a return rate of 5.5%. The deliverables are a nine-sheet Excel
workbook, an Arabic PDF report, a bilingual one-page executive summary, six charts, a static dashboard and a live
app with filters and CSV export.

## How it is put together

`analysis.py` does the cleaning, the KPIs, the charts and the workbook; `report.py` and `executive_summary.py`
build the PDFs; a FastAPI app serves the same numbers over HTTP from Postgres (SQLite in tests) with a server-
rendered Arabic UI. Detail in `docs/ARCHITECTURE.md`; the reasoning in `docs/DECISIONS.md`.

## The hard parts, and what was done about them

**Deciding what revenue means.** Counting every row inflates revenue with cancellations and returns. The analysis
counts delivered orders only and reports the 5.5% return rate next to the total, so the headline number and the
business reality appear together.

**One definition, three deliverables.** The workbook, the PDF and the app are built from the same cleaned file and
the same rules. The cost is that a definition change means regenerating all three, which is cheaper than three
answers to the same question.

**A cleaning step you can re-run.** The raw file is never edited; the cleaning is code, so a reviewer can re-run it
and get 2,388 rows again, and the 47 dropped rows are part of the record rather than a silent filter.

**A status file that shows a bad run.** The committed `status.json` records 44 tests passed and 0 failed, and a
load block with 200 requests and 200 errors. The test count is usable; the p95 is not, and the docs say which is
which.

## Numbers, measured

| Measure | Number | Where it came from |
| --- | --- | --- |
| Tests | 44 (36 unit, 8 end-to-end), 0 failed | `status.json`, 19 December 2026 |
| Coverage | 86.1% statements, branches, functions and lines | the coverage summary of that run |
| Load run | 200 requests, 200 errors, p95 56.7 ms | the same file; the error count is the finding |
| Data | 2,435 raw rows → 2,388 cleaned; 2,112 delivered orders | `data/` and `analysis.py` |
| Results | 2,864,706 EGP revenue, 1,356 EGP average order, 70.4% repeat, 5.5% returns | the analysis outputs |

## What is deliberately not there

No forecast for next year: the request was a review, and a forecast on one year of data would be a guess dressed
as analysis. A restore drill runs (scripts/restore-drill.py) and its report is committed at `docs/restore-drill.json`: 1 tables and 2388 rows matched after restoring a backup into a scratch database. Staging is not live yet: the branch and the Vercel project exist and the deploy is scheduled.

---

# دراسة حالة: نور ستور — سنة مبيعات بحسابها الظاهر

**النسخة الشغالة.** https://noor-sales-analysis.vercel.app · **الكود.** https://github.com/moamen-altanahy/noor-sales-analysis

الأرقام تحت من `status.json` (19 ديسمبر 2026) ومن مخرجات التحليل في الريبو.

## المشكلة

سنة متجر أونلاين عادةً بتخلص لشيت فيه pivot table وسكرين شوت في سلايد. ومحدش يقدر يقول أنهي سطور اتشالت، ولا
ليه شهر معين كان عالي، ولا نسبة تكرار الشراء محسوبة على الطلبات ولا على العملاء. التحليل مالوش قيمة غير لو
التنضيف ظاهر والأرقام نفسها بتظهر في التقرير والشيت والتطبيق.

## إيه اللي اتبنى

تحليل سنة كاملة لمتجر مصري: 2,435 سطر خام اتنضفوا لـ2,388، والـ47 سطر اللي اتشالوا محسوبين. الطلبات المسلّمة
(2,112) طلعت 2,864,706 جنيه إيراد، ومتوسط طلب 1,356 جنيه، وأفضل شهر نوفمبر 2025 بـ317,220 جنيه (11.1% من
السنة)، وHome & Kitchen حوالي 30% من الإيراد، وأعلى منتج الـair fryer، وتكرار الشراء 70.4%، ونسبة المرتجعات
5.5%. المخرجات: ملف إكسيل بتسع شيتات، وتقرير PDF عربي، وملخص تنفيذي صفحة واحدة عربي/إنجليزي، وستة رسوم،
وداشبورد ثابت، وتطبيق شغال بفلاتر وتصدير CSV.

## إزاي مبني

`analysis.py` بيعمل التنضيف والمؤشرات والرسوم والشيت؛ و`report.py` و`executive_summary.py` بيبنوا الـPDF؛ وتطبيق
FastAPI بيقدم نفس الأرقام على HTTP من Postgres (وSQLite في الاختبارات) بواجهة عربي من السيرفر. التفاصيل في
`docs/ARCHITECTURE.md` والقرارات في `docs/DECISIONS.md`.

## أصعب الحاجات، وإيه اللي اتعمل فيها

**تحديد معنى الإيراد.** جمع كل السطور بينفخ الإيراد بالملغي والمرتجع. التحليل بيحسب الطلبات المسلّمة بس
وبيعرض نسبة المرتجعات 5.5% جنب الإجمالي، فالرقم الرئيسي وواقع البيزنس بيظهروا مع بعض.

**تعريف واحد وتلات مخرجات.** الشيت والـPDF والتطبيق مبنيين من نفس الملف المنضف ونفس القواعد. التمن إن تغيير
تعريف يعني إعادة توليد التلاتة، وده أرخص من تلات إجابات على نفس السؤال.

**خطوة تنضيف تقدر تعيدها.** الملف الخام مش بيتعدّل؛ التنضيف كود، فالمراجع يعيده ويطلع 2,388 سطر تاني، والـ47
سطر اللي اتشالوا جزء من السجل مش فلتر مخفي.

**ملف حالة بيوضح تشغيل وحش.** `status.json` المرفوع بيسجل 44 اختبار ناجح و0 فاشل، وتشغيل ضغط بـ200 طلب و200
خطأ. عدد الاختبارات ينفع؛ الـp95 لأ، والدوكس بتقول مين فيهم إيه.

## الأرقام، مقاسة

| المقياس | الرقم | مصدره |
| --- | --- | --- |
| الاختبارات | 44 (36 unit و8 end-to-end)، صفر فاشل | `status.json`، 19 ديسمبر 2026 |
| التغطية | 86.1% في statements وbranches وfunctions وlines | ملخص التغطية لنفس التشغيل |
| تشغيل الضغط | 200 طلب، 200 خطأ، p95 = 56.7 مللي | نفس الملف؛ عدد الأخطاء هو الملاحظة |
| البيانات | 2,435 سطر خام → 2,388 منضف؛ 2,112 طلب مسلّم | `data/` و`analysis.py` |
| النتائج | إيراد 2,864,706 جنيه، متوسط طلب 1,356، تكرار 70.4%، مرتجعات 5.5% | مخرجات التحليل |

## اللي مش موجود بالقصد

مفيش تنبؤ للسنة الجاية: الطلب كان مراجعة، والتنبؤ على سنة واحدة هيبقى تخمين لبس لبس تحليل. مفيش اختبار
استعادة مسجل. ومفيش بيئة staging بقاعدة بيانات خاصة.
