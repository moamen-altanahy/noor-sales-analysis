"use strict";
/* The sales page's client script, in TypeScript.
 *
 * Compiled to ui/dist/page.js by `npm run build` and inlined into the page by app/ui.py, so the
 * browser runs this file's output and nothing else. The payload shape is what /api/analysis returns.
 */
function byId(id) {
    const el = document.getElementById(id);
    if (!el)
        throw new Error("missing element #" + id);
    return el;
}
function filters() {
    return "category=" + encodeURIComponent(byId("cat").value)
        + "&city=" + encodeURIComponent(byId("city").value);
}
const CFG = {
    url: function () { return "/api/analysis?" + filters(); },
    kpis: [
        { key: "r", label: "الإيراد (جنيه)", fmt: "money", value: function (d) { return d.kpi.revenue; } },
        { key: "o", label: "الطلبات المسلّمة", fmt: "num", value: function (d) { return d.kpi.orders; } },
        { key: "a", label: "متوسط الطلب (جنيه)", fmt: "money", value: function (d) { return d.kpi.aov; } },
        { key: "rp", label: "معدل تكرار الشراء", fmt: "pct", value: function (d) { return d.kpi.repeat_rate; } },
        { key: "rt", label: "معدل المرتجعات", fmt: "pct", value: function (d) { return d.kpi.return_rate; } },
        { key: "c", label: "معدل الإلغاء", fmt: "pct", value: function (d) { return d.kpi.cancel_rate; } }
    ],
    tables: [
        { title: "الإيراد الشهري", rows: function (d) { return d.monthly; }, limit: 12,
            cols: [{ k: "name", label: "الشهر" }, { k: "revenue", label: "الإيراد", fmt: "money" },
                { k: "orders", label: "الطلبات", fmt: "num" }, { k: "mom", label: "النمو", fmt: "pct" }] },
        { title: "الفئات", rows: function (d) { return d.categories; }, limit: 6,
            cols: [{ k: "name", label: "الفئة" }, { k: "revenue", label: "الإيراد", fmt: "money" }, { k: "share", label: "الحصة", fmt: "pct" }] },
        { title: "أعلى المدن", rows: function (d) { return d.cities; }, limit: 6,
            cols: [{ k: "name", label: "المدينة" }, { k: "revenue", label: "الإيراد", fmt: "money" }, { k: "orders", label: "الطلبات", fmt: "num" }] },
        { title: "أعلى المنتجات", rows: function (d) { return d.products; }, limit: 8,
            cols: [{ k: "name", label: "المنتج" }, { k: "revenue", label: "الإيراد", fmt: "money" }, { k: "units", label: "الوحدات", fmt: "num" }] }
    ],
    downloads: [
        { label: "تنزيل التقرير (CSV)", href: function () { return "/api/report.csv?" + filters(); } },
        { label: "تنزيل الطلبات (CSV)", href: function () { return "/api/orders.csv?" + filters(); } }
    ],
    bind: function (load) {
        load();
        byId("cat").addEventListener("change", load);
        byId("city").addEventListener("change", load);
    }
};
function fmt(v, f) {
    if (v == null)
        return "-";
    if (f === "money")
        return Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    if (f === "pct")
        return (Number(v) * 100).toFixed(1) + "%";
    if (f === "num")
        return Number(v).toLocaleString("en-US");
    return String(v);
}
async function load() {
    let d;
    try {
        d = await (await fetch(CFG.url())).json();
    }
    catch (e) {
        byId("kpis").innerHTML = '<div class="kpi"><b>!</b><span>تعذر تحميل البيانات</span></div>';
        byId("tables").innerHTML = '<p style="padding:12px">تعذر تحميل الجداول، جرّب تحديث الصفحة.</p>';
        return;
    }
    const k = byId("kpis");
    k.innerHTML = "";
    CFG.kpis.forEach(function (def) {
        const el = document.createElement("div");
        el.className = "kpi";
        el.innerHTML = "<b>" + fmt(def.value ? def.value(d) : "", def.fmt) + "</b><span>" + def.label + "</span>";
        k.appendChild(el);
    });
    const t = byId("tables");
    t.innerHTML = "";
    CFG.tables.forEach(function (def) {
        const h = document.createElement("h2");
        h.textContent = def.title;
        t.appendChild(h);
        const rows = (def.rows(d) || []).slice(0, def.limit || 10);
        const tb = document.createElement("table");
        let html = "<tr>" + def.cols.map(function (c) { return "<th>" + c.label + "</th>"; }).join("") + "</tr>";
        rows.forEach(function (r) {
            html += "<tr>" + def.cols.map(function (c) { return "<td>" + fmt(r[c.k], c.fmt || "") + "</td>"; }).join("") + "</tr>";
        });
        tb.innerHTML = html;
        t.appendChild(tb);
    });
    const dl = byId("dls");
    dl.innerHTML = "";
    CFG.downloads.forEach(function (def) {
        const a = document.createElement("a");
        a.className = "dl";
        a.textContent = def.label;
        a.href = def.href();
        dl.appendChild(a);
    });
}
document.addEventListener("DOMContentLoaded", function () {
    (CFG.bind || function () { })(load);
    if (!CFG.bind)
        load();
});
