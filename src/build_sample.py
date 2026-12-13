import json, os, subprocess
A = json.load(open("data/processed/aggregates.json")); K, S = A["kpi"], A["scope"]
F = lambda v: f"{v:,.0f}"
P = lambda v: f"{v:.1f}%"
by = {int(float(k)): v for k, v in A["by_year_added"].items()}
topc = list(A["top_countries"].items()); topg = list(A["top_genres"].items())
one_season = 66.7

CSS = """
@font-face{font-family:Bebas;src:url("../assets/fonts/BebasNeue-Regular.ttf")}
@font-face{font-family:InterX;src:url("../assets/fonts/Inter.ttf")}
@font-face{font-family:PlexAR;src:url("../assets/fonts/IBMPlexSansArabic-Regular.ttf")}
@font-face{font-family:PlexAR;font-weight:700;src:url("../assets/fonts/IBMPlexSansArabic-Bold.ttf")}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:PlexAR,InterX,sans-serif;color:#12141A;font-size:10pt;line-height:1.65}
.page{padding:16mm 15mm;height:297mm;position:relative;page-break-after:always}
.page:last-child{page-break-after:auto}
.kicker{font-family:InterX;font-size:7.8pt;letter-spacing:2.2px;text-transform:uppercase;color:#E50914;font-weight:600}
h1{font-family:Bebas;font-size:32pt;line-height:.95;color:#0B0B0F;margin:3mm 0 2mm}
h1 em{color:#E50914;font-style:normal}
.sub{font-size:11pt;color:#3B4150;margin-bottom:4mm}
.shot{background:#0B0B0F;border-radius:3mm;padding:3mm;margin:4mm 0}
.shot img{width:100%;display:block;border-radius:2mm}
.finds{display:grid;grid-template-columns:1fr;gap:3mm;margin-top:2mm}
.find{background:#F6F7F9;border-right:3px solid #E50914;border-radius:2mm;padding:3mm 3.6mm}
.find b{display:block;font-size:10.6pt;margin-bottom:1mm}
.find span{font-size:9pt;color:#4A5162}
ul{margin:2mm 0 0 5mm}li{margin-bottom:1.4mm;font-size:9.6pt}
.small{font-size:8.4pt;color:#5F6778;line-height:1.6}
.foot{position:absolute;bottom:10mm;left:15mm;right:15mm;border-top:1px solid #E3E6EC;padding-top:2.5mm;
 display:flex;justify-content:space-between;font-size:7.6pt;color:#5F6778;font-family:InterX}
.tag{display:inline-block;background:#0B0B0F;color:#fff;font-family:InterX;font-size:8pt;letter-spacing:1.4px;
 padding:1.4mm 3mm;border-radius:1.4mm;margin-bottom:3mm}
table{width:100%;border-collapse:collapse;font-size:9pt;margin-top:2mm}
td{padding:1.8mm 1.5mm;border-bottom:1px solid #E3E6EC}
td.k{color:#5F6778;width:34mm}
"""

HTML = f"""<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<section class="page">
 <div class="kicker">Work sample · نموذج عمل</div>
 <h1>NETFLIX<br><em>CATALOGUE</em></h1>
 <div class="sub">تحليل كتالوج نتفليكس: {F(S['titles'])} عنوانًا · {S['countries']} دولة · لقطة حتى 16 يناير 2021</div>
 <div class="shot"><img src="../figures/dashboard_preview.png"></div>
 <div class="finds">
  <div class="find"><b>الكتالوج بُني بسرعة ثم توقّف</b><span>443 عنوانًا أُضيف في 2016، ثم 2,153 في 2019، ثم 2,009 في 2020. و{P(73.3)} من الكتالوج إنتاج العقد 2010–2019.</span></div>
  <div class="find"><b>عالمي لا أمريكي</b><span>الولايات المتحدة {F(topc[0][1])} عنوانًا، الهند {F(topc[1][1])}، المملكة المتحدة {F(topc[2][1])}، كندا {F(topc[3][1])}، فرنسا {F(topc[4][1])}. وأكثر أسماء التمثيل حضورًا من السينما الهندية.</span></div>
  <div class="find"><b>مصمّم لجمهور ناضج وجلسة واحدة</b><span>{P(K['tv_ma_share'])} بترخيص TV-MA، و{P(one_season)} من المسلسلات موسم واحد، ووسيط مدة الفيلم 98 دقيقة.</span></div>
 </div>
 <div class="foot"><div>Analyst Com · Netflix Catalogue Analysis</div><div>صفحة 1 من 2</div></div>
</section>
<section class="page">
 <div class="tag">WHAT'S INSIDE</div>
 <h1 style="font-size:24pt">ما يحتويه المشروع</h1>
 <table>
  <tr><td class="k">البيانات</td><td>كتالوج Netflix العام ({F(S['titles'])} عنوانًا، 12 عمودًا)، منظّف وموثّق خطوة بخطوة</td></tr>
  <tr><td class="k">ملف Excel</td><td>9 أوراق: لوحة مؤشرات بتصميم كامل، جدول البيانات كاملًا، تحليل النمو والأنواع والدول والتصنيف والمدد، سجل تنظيف، قاموس بيانات</td></tr>
  <tr><td class="k">التقرير</td><td>8 صفحات بالعربية والإنجليزية: ثلاثة أسئلة عمل، نتائج محسوبة، توصيات، وحدود تحليل</td></tr>
  <tr><td class="k">الكود</td><td>مستودع GitHub: سكربتات البناء والرسوم والتقرير، واستعلامات SQL للتحقق، وREADME يشرح إعادة الإنتاج بأمر واحد</td></tr>
  <tr><td class="k">الوقت</td><td>من الملف الخام إلى التقرير: يوم عمل واحد</td></tr>
 </table>
 <h1 style="font-size:20pt;margin-top:8mm">ماذا يعني ذلك لعميلك</h1>
 <ul>
  <li>أرقام تُقرأ كقرار، لا رسوم تُملأ: كل نتيجة مرتبطة بسؤال عمل وسطر توصية.</li>
  <li>ملف يُفتح ويُستخدم: لوحة مؤشرات للعرض، وجدول بيانات كامل للعمل اليومي.</li>
  <li>قابل لإعادة الإنتاج: نفس السكربتات تعمل على ملفك الجديد بلا إعادة بناء من الصفر.</li>
  <li>تسليم بصيغتين: Excel للفريق، PDF للإدارة، ونفس الهوية البصرية في الاثنين.</li>
 </ul>
 <div class="small" style="margin-top:8mm">البيانات عامة ومتاحة للاستخدام العام، والتحليل والتصميم من إعدادنا. لا يحتوي المشروع أي بيانات مشاهدة أو بيانات خاصة، ولا ينسب أي شيء إلى Netflix.
 <br>Analyst Com — إعداد: Trikaa · مراجعة: Instinct · بإشراف Alex Mo</div>
 <div class="foot"><div>Analyst Com · Netflix Catalogue Analysis</div><div>صفحة 2 من 2</div></div>
</section></body></html>"""
open("docs/sample.html", "w").write(HTML)
subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
                "--virtual-time-budget=8000","--no-pdf-header-footer",
                "--print-to-pdf=docs/Netflix_Sample_Kafiil.pdf",
                "file:///downloads/netflix-analytics/docs/sample.html"], check=False)
print("ok", os.path.getsize("docs/Netflix_Sample_Kafiil.pdf"))
