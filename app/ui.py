from pathlib import Path

PAGE = "<!doctype html>\n<html lang=\"ar\" dir=\"rtl\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230f766e'/%3E%3Ctext x='16' y='22' font-size='17' font-family='Arial' font-weight='700' text-anchor='middle' fill='white'%3EM%3C/text%3E%3C/svg%3E\">\n<title>تحليل مبيعات متجر نور 2025</title>\n<style>\n*{box-sizing:border-box}\nbody{font-family:Tahoma,'Segoe UI',Arial,sans-serif;direction:rtl;margin:0;background:#f4f6f8;color:#1c2733}\nheader{background:#1e40af;color:#fff;padding:18px 16px}\nheader h1{margin:0 0 6px;font-size:20px}\nheader p{margin:0;font-size:13px;opacity:.92}\nmain{max-width:960px;margin:0 auto;padding:14px}\n.row{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px;align-items:center}\nselect,input,button,a.dl{font-family:inherit;font-size:13px;padding:8px 10px;border:1px solid #ccd5dd;border-radius:8px;background:#fff;color:#1c2733}\na.dl{display:inline-block;text-decoration:none;border-color:#1e40af;color:#1e40af;font-weight:700}\na.dl:hover{background:#1e40af;color:#fff}\n.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-bottom:14px}\n.kpi{background:#fff;border:1px solid #e2e8ee;border-radius:10px;padding:12px}\n.kpi b{display:block;font-size:19px;margin-bottom:4px}\n.kpi span{font-size:12px;color:#5b6b7b}\n#tables{overflow-x:auto}table{display:table;width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden;margin-bottom:14px;font-size:13px}\nth,td{padding:8px 10px;border-bottom:1px solid #eef1f4;text-align:right}\nth{background:#eef3f6;font-size:12px;color:#41505f}\nh2{font-size:16px;margin:18px 0 8px}\nfooter{max-width:960px;margin:0 auto;padding:14px;font-size:12px;color:#5b6b7b}\n</style>\n</head>\n<body>\n<header><h1>تحليل مبيعات متجر نور 2025</h1><p>مبيعات متجر إلكتروني على مدار 2025: الإيراد الشهري والفئات والمدن والمنتجات، مع مرشحات وتقارير قابلة للتنزيل.</p></header>\n<main>\n<div class=\"row\" id=\"controls\"><label>الفئة</label><select id=\"cat\"><option value=\"ALL\">كل الفئات</option><option>Beauty</option><option>Electronics</option><option>Fashion</option><option>Home & Kitchen</option><option>Sports</option></select><label>المدينة</label><select id=\"city\"><option value=\"ALL\">كل المدن</option><option>Alexandria</option><option>Assiut</option><option>Aswan</option><option>Cairo</option><option>Giza</option><option>Ismailia</option><option>Luxor</option><option>Mansoura</option><option>Tanta</option><option>Zagazig</option></select></div>\n<div class=\"kpis\" id=\"kpis\"></div>\n<div id=\"tables\"></div>\n<div class=\"row\" id=\"dls\"></div>\n</main>\n<footer>البيانات: 2,435 سطر طلب خام، بعد التنظيف 2,388 سطرا (إزالة 35 مكررا و12 كمية غير صالحة). الإيراد والطلبات تُحسب على الطلبات المسلّمة فقط.</footer>\n<script>\n/*__PAGE_JS__*/\n</script>\n</body>\n</html>"

_NCSS = """<style>
.nlist{display:flex;flex-direction:column;gap:8px;margin-top:10px}
.nitem{background:#fff;border:1px solid #e3e8ee;border-radius:8px;padding:8px 10px}
.nmeta{display:flex;justify-content:space-between;gap:8px;font-size:12px;color:#5b6b7b;margin-bottom:4px}
.nbody{font-size:13px;line-height:1.5;overflow-wrap:anywhere}
.nempty{font-size:12px;color:#5b6b7b;margin:8px 0 0}
</style>"""

_NHTML = """<section id="monthnotes"><h2>\u0645\u0644\u0627\u062d\u0638\u0627\u062a \u0627\u0644\u0634\u0647\u0648\u0631</h2>
<p style="font-size:12px;color:#5b6b7b;margin:0 0 8px">\u0627\u062e\u062a\u0631 \u0634\u0647\u0631\u0627 \u0648\u0627\u0643\u062a\u0628 \u0645\u0644\u0627\u062d\u0638\u0629 \u0639\u0646\u0647. \u0627\u0644\u0645\u0644\u0627\u062d\u0638\u0629 \u062a\u064f\u062d\u0641\u0638 \u0641\u064a \u0642\u0627\u0639\u062f\u0629 \u0628\u064a\u0627\u0646\u0627\u062a Postgres \u0648\u064a\u0631\u0627\u0647\u0627 \u0643\u0644 \u0632\u0627\u0626\u0631\u060c \u0645\u0639 \u0625\u064a\u0631\u0627\u062f \u0627\u0644\u0634\u0647\u0631 \u0648\u0639\u062f\u062f \u0637\u0644\u0628\u0627\u062a\u0647.</p>
<div class="row"><select id="nmonth">{months}</select><input id="nbody" maxlength="300" placeholder="\u0627\u0644\u0645\u0644\u0627\u062d\u0638\u0629" style="flex:1;min-width:160px"><button id="nsave">\u062d\u0641\u0638</button></div>
<div id="nmsg" style="font-size:12px;color:#b3352b"></div>
<div id="nlist" class="nlist"></div></section>"""

_NJS = """(function(){
function esc(s){return String(s).replace(/[&<>]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;"}[c];});}
function money(n){return Number(n).toLocaleString("en-US",{maximumFractionDigits:0})+" \u062c.\u0645";}
function show(){
  fetch("/api/month-notes").then(function(r){return r.json();}).then(function(d){
    var ns=d.notes||[];var t=document.getElementById("nlist");
    if(!ns.length){t.innerHTML='<p class="nempty">\u0644\u0627 \u0645\u0644\u0627\u062d\u0638\u0627\u062a \u0628\u0639\u062f.</p>';return;}
    var h="";
    ns.forEach(function(x){
      h+='<div class="nitem"><div class="nmeta"><span>'+esc(x.month)+' \u00b7 '+esc(x.orders)+' \u0637\u0644\u0628 \u00b7 '+money(x.revenue)+'</span><span>'+esc((x.created_at||"").slice(0,10))+'</span></div><div class="nbody">'+esc(x.body)+'</div></div>';
    });
    t.innerHTML=h;
  }).catch(function(){});
}
document.addEventListener("DOMContentLoaded",function(){
  show();
  document.getElementById("nsave").addEventListener("click",function(){
    var msg=document.getElementById("nmsg");msg.textContent="";
    var body={month:document.getElementById("nmonth").value,body:document.getElementById("nbody").value};
    fetch("/api/month-notes",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}).then(function(r){
      if(!r.ok){return r.json().then(function(e){throw new Error(e.detail||"error");});}
      document.getElementById("nbody").value="";show();
    }).catch(function(e){msg.textContent="\u062a\u0639\u0630\u0631 \u0627\u0644\u062d\u0641\u0638: "+e.message;});
  });
});
})();"""

PAGE = PAGE.replace('<div class="row" id="dls"></div>', '<div class="row" id="dls"></div>' + _NHTML + _NCSS, 1)
PAGE = PAGE.replace('</script>', _NJS + '</script>', 1)

# The footer badge: tests and coverage read from this app's own status file at load, hidden when
# the file is missing. No version number is printed.
FOOTER_BADGE = r"""<div id="footer-badge" hidden style="text-align:center;font-size:12px;line-height:1.5;color:#52636d;padding:16px 12px 20px;font-family:'Segoe UI',Tahoma,Arial,sans-serif"></div>
<script id="footer-badge-script">(function(){var e=document.getElementById('footer-badge');if(!e)return;
function put(s){if(!s)return false;var t=s.tests&&typeof s.tests.total==='number'?s.tests.total:null;var c=s.coverage?(s.coverage.lines!=null?s.coverage.lines:s.coverage.statements):null;if(t==null&&c==null)return false;var p=[];if(t!=null)p.push(t+' tests');if(c!=null)p.push((Math.round(c*10)/10)+'% coverage');e.textContent=p.join(' \u00b7 ');e.hidden=false;return true;}
fetch('/status.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(s){if(put(s))return;throw 0;}).catch(function(){fetch('/api/status',{cache:'no-store'}).then(function(r){return r.ok?r.json():null;}).then(function(s){put(s);}).catch(function(){});});})();</script>"""
PAGE = PAGE.replace('</body>', FOOTER_BADGE + '</body>', 1)

# The page's client script is TypeScript: ui/src/page.ts, compiled to ui/dist/page.js by
# `npm run build` in ui/. CI typechecks it and rebuilds it on every push and fails if the
# committed build drifts from the source. A missing build is a loud error, not a silent page.
_UI_DIST = Path(__file__).resolve().parent.parent / "ui" / "dist" / "page.js"


def _page_js() -> str:
    try:
        return _UI_DIST.read_text(encoding="utf-8")
    except FileNotFoundError as exc:  # pragma: no cover - CI builds before it deploys
        raise RuntimeError(
            "ui/dist/page.js is missing: run `npm ci && npm run build` in ui/ before starting the app"
        ) from exc


PAGE = PAGE.replace("/*__PAGE_JS__*/", _page_js())
