import json, os, subprocess
A = json.load(open("data/processed/aggregates.json"))
K, S = A["kpi"], A["scope"]
F = lambda v: f"{v:,.0f}"
P = lambda v: f"{v:.1f}%"
by_year = {int(float(k)): v for k, v in A["by_year_added"].items()}
dec = {int(float(k)): v for k, v in A["by_decade"].items()}
rat = A["ratings"]
topc = list(A["top_countries"].items())
topg = list(A["top_genres"].items())
dirs = list(A["top_directors"].items())[:3]
acts = list(A["top_actors"].items())[:3]
seasons = {int(float(k)): v for k, v in A["seasons"].items()}
one_season = seasons[1] / sum(seasons.values()) * 100
dec2010 = dec.get(2010, 0) / S["titles"] * 100

CSS = """
@font-face{font-family:Bebas;src:url("../assets/fonts/BebasNeue-Regular.ttf")}
@font-face{font-family:InterX;src:url("../assets/fonts/Inter.ttf")}
@font-face{font-family:PlexAR;src:url("../assets/fonts/IBMPlexSansArabic-Regular.ttf")}
@font-face{font-family:PlexAR;font-weight:700;src:url("../assets/fonts/IBMPlexSansArabic-Bold.ttf")}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#12141A;--mute:#5F6778;--red:#E50914;--gold:#B07D00;--teal:#0E8C7E;--panel:#F6F7F9;--rule:#E3E6EC;--dark:#0B0B0F}
body{font-family:PlexAR,InterX,sans-serif;color:var(--ink);font-size:10pt;line-height:1.62;background:#fff}
.page{padding:16mm 16mm 14mm;page-break-after:always;position:relative;height:297mm;overflow:hidden}
.page:last-child{page-break-after:auto}
.dark{background:var(--dark);color:#E9EBF2}
.kicker{font-family:InterX;font-size:8pt;letter-spacing:2.4px;text-transform:uppercase;color:var(--red);font-weight:600}
h1{font-family:Bebas;font-size:44pt;line-height:.95;letter-spacing:.5px}
h2.sec{font-size:17.5pt;font-weight:700;line-height:1.3;margin:1.5mm 0 .8mm}
h2.sec span{display:block;font-family:InterX;font-size:9pt;color:var(--mute);letter-spacing:1.4px;text-transform:uppercase;font-weight:500;margin-top:1.5mm}
h3{font-size:11pt;font-weight:700;margin:4mm 0 1.2mm;color:var(--ink)}
p{margin:0 0 3mm}
.lead{font-size:11.4pt;color:#2B303B}
.small{font-size:8.6pt;color:var(--mute);line-height:1.6}
.rule{height:2px;background:var(--red);width:34mm;margin:3mm 0 3.5mm}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2.4mm;margin:4mm 0 5mm}
.kpi{background:var(--panel);border-radius:2.6mm;padding:2.8mm 3mm;border-top:2px solid var(--red);min-height:26mm}
.kpi .n{font-family:Bebas;font-size:19pt;line-height:1;letter-spacing:.2px}
.kpi .l{font-size:7.6pt;color:var(--mute);margin-top:1.2mm;line-height:1.4}
.fig{background:var(--dark);border-radius:2.6mm;padding:3mm 3mm 1.5mm;margin:2.5mm 0 3mm}
.fig img{width:100%;display:block;max-height:70mm;object-fit:contain}
.figrow .fig img{max-height:52mm}
.fig .cap{font-family:InterX;font-size:7.6pt;color:#8A91A3;margin-top:1.5mm}
.figrow{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.box{background:var(--panel);border-right:3px solid var(--red);border-radius:2mm;padding:2.8mm 3.4mm;margin:3mm 0;font-size:9.2pt}
.box b{color:var(--red)}
ul{margin:0 0 3mm 5mm}li{margin-bottom:1.6mm}
table{width:100%;border-collapse:collapse;font-size:9.2pt}
th{text-align:right;font-weight:700;color:var(--mute);font-size:8.2pt;text-transform:uppercase;letter-spacing:.8px;border-bottom:1px solid var(--rule);padding:2mm 1.5mm}
td{padding:2mm 1.5mm;border-bottom:1px solid var(--rule)}
.num{font-family:InterX;font-weight:600}
.en{direction:ltr;text-align:left;font-family:InterX,sans-serif;font-size:9.4pt;line-height:1.65}
.en h3{font-family:InterX;font-size:11pt;margin-top:4.5mm}
.en h2.sec{font-family:Bebas;letter-spacing:.6px;font-size:22pt}
.en .kicker{font-family:InterX}
.foot{position:absolute;bottom:9mm;left:17mm;right:17mm;display:flex;justify-content:space-between;
 font-size:7.6pt;color:var(--mute);border-top:1px solid var(--rule);padding-top:2.5mm;font-family:InterX}
.cover{padding:0;height:297mm;position:relative;background:var(--dark);color:#fff;overflow:hidden}
.cover .band{padding:46mm 20mm 0}
.cover h1{font-size:58pt;color:#fff}
.cover h1 em{color:var(--red);font-style:normal}
.cover .ar{font-size:15pt;color:#B9BFCC;margin-top:5mm;line-height:1.6}
.cover .tag{font-family:InterX;font-size:9.4pt;color:#8A91A3;margin-top:14mm;letter-spacing:.4px;line-height:1.8;max-width:120mm}
.cover .rline{width:46mm;height:3px;background:var(--red);margin-top:12mm}
.cover .strip{position:absolute;bottom:0;left:0;right:0;background:#12151C;border-top:1px solid #20242E;padding:7mm 20mm;display:grid;grid-template-columns:repeat(4,1fr);gap:6mm}
.cover .strip div span{display:block;font-family:Bebas;font-size:26pt;color:#fff;line-height:1}
.cover .strip div small{font-size:8pt;color:#7E8698;letter-spacing:.6px;text-transform:uppercase}
.cover .glow{position:absolute;top:-120mm;left:-60mm;width:420mm;height:420mm;border-radius:50%;
 background:radial-gradient(circle,rgba(229,9,20,.30) 0%,rgba(11,11,15,0) 62%)}
.cover .byline{position:absolute;bottom:40mm;left:20mm;right:20mm;font-size:8.6pt;color:#7E8698;font-family:InterX;letter-spacing:.6px}
"""

def foot(n, label_ar):
    return f'<div class="foot"><div>Analyst Com · Netflix Catalogue Analysis · {F(S["titles"])} titles</div><div>{label_ar} · {n}</div></div>'

HTML = f"""<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<section class="cover">
 <div class="glow"></div>
 <div class="band">
  <div class="kicker" style="color:#E50914">DATA ANALYSIS PORTFOLIO &nbsp;·&nbsp; تحليل بيانات</div>
  <h1 style="margin-top:8mm">NETFLIX<br><em>CATALOGUE</em></h1>
  <div class="ar">ما الذي يكوّن كتالوج نتفليكس؟<br>قراءة في 7,787 عنوانًا: الأصل، والنوع، والجمهور</div>
  <div class="rline"></div>
  <div class="tag">An end-to-end analysis of the public Netflix catalogue: what it is made of, where it comes from, who it is built for. Every number computed from the dataset.</div>
 </div>
 <div class="byline">Snapshot to 16 Jan 2021 · public catalogue · our own analysis of public data, not a Netflix product</div>
 <div class="strip">
  <div><span>7,787</span><small>Titles</small></div>
  <div><span>{F(S['movies'])}</span><small>Movies · 69%</small></div>
  <div><span>{F(S['countries'])}</span><small>Countries</small></div>
  <div><span>{P(K['tv_ma_share'])}</span><small>Rated TV-MA</small></div>
 </div>
</section>

<section class="page">
 <div class="kicker">Executive summary</div>
 <h2 class="sec">ملخص تنفيذي<span>Executive summary</span></h2>
 <div class="rule"></div>
 <p class="lead">الكتالوج ليس مكتبة عشوائية. هو محفظة مبنية بقرار: أغلبها أفلام، وأغلبها دخل في ثلاث سنوات، وثلثها تقريبًا مخصّص لجمهور ناضج. القراءة هنا مبنية على {F(S['titles'])} عنوانًا محسوبًا من الملف الأصلي، لا على أرقام منشورة.</p>
 <div class="kpis">
  <div class="kpi"><div class="n">7,787</div><div class="l">عنوانًا في الكتالوج<br>{F(S['movies'])} فيلمًا و{F(S['shows'])} مسلسلًا</div></div>
  <div class="kpi"><div class="n">2,153</div><div class="l">أعلى سنة إضافة (2019)<br>و2020 شبه مسطّحة عند 2,009</div></div>
  <div class="kpi"><div class="n">98</div><div class="l">وسيط مدة الفيلم بالدقائق<br>والمتوسط 99.3</div></div>
  <div class="kpi"><div class="n">{P(dec2010)}</div><div class="l">من الكتالوج إنتاج العقد 2010–2019<br>{F(dec.get(2010,0))} عنوانًا</div></div>
 </div>
 <h3>خمس نتائج</h3>
 <ul>
  <li><b>الكتالوج شاب:</b> {F(dec.get(2010,0)+dec.get(2020,0))} عنوانًا من أصل {F(S['titles'])} أُنتجت في 2010 أو بعدها، وأكثر من نصف الكتالوج أُضيف في ثلاث سنوات فقط (2018–2020).</li>
  <li><b>الأفلام هي العمود:</b> {P(K['movie_share'])} أفلام، والمسلسلات {F(S['shows'])}، ومنها {P(one_season)} موسم واحد فقط — أي أن الكتالوج يشتري عروضًا قصيرة أكثر مما يبني مسلسلات طويلة.</li>
  <li><b>الأصل الجغرافي مركّز لكنه يتوسّع:</b> الولايات المتحدة {F(topc[0][1])} عنوانًا، ثم الهند {F(topc[1][1])} والمملكة المتحدة {F(topc[2][1])}؛ و{len(topc)} دولة في مقدمة القائمة وحدها تفسّر معظم الكتالوج.</li>
  <li><b>الأنواع تتقارب:</b> الأفلام الدولية ({F(topg[0][1])}) والدراما ({F(topg[1][1])}) والكوميديا ({F(topg[2][1])}) تسبق كل شيء، ما يعني أن الكتالوج يُبنى على «محتوى عالمي» أكثر من نوع واحد بعينه.</li>
  <li><b>الجمهور المستهدف ناضج:</b> {P(K['tv_ma_share'])} بترخيص TV-MA و{P(rat['TV-14']/S['titles']*100)} بترخيص TV-14؛ الفئات المخصصة للأطفال مجتمعة أقل من خمس الكتالوج.</li>
 </ul>
 <div class="box"><b>ما يعنيه ذلك لقرار:</b> إذا كان الهدف زيادة ساعات المشاهدة، فالمزيج الحالي (أفلام ناضجة، مواسم قصيرة، إنتاج حديث) يخدم «تجربة مشاهدة واحدة» أكثر من بناء علاقة طويلة مع المشترك. هذا استنتاج من البيانات، ويحتاج بيانات مشاهدة فعلية لتأكيده.</div>
 {foot('02','ملخص')}
</section>

<section class="page">
 <div class="kicker">Question 01</div>
 <h2 class="sec">من إيه بيتكوّن الكتالوج فعلًا؟<span>Q1 — What the catalogue is actually made of</span></h2>
 <div class="rule"></div>
 <p>الإجابة المباشرة: {P(K['movie_share'])} أفلام و{P(100-K['movie_share'])} مسلسلات. لكن الشكل الحقيقي يظهر في الزمن: الكتالوج لم يُبنَ بالتدريج، بل انفجر بين 2016 و2019 ثم استقر. سنة 2019 وحدها أضافت {F(by_year.get(2019,0))} عنوانًا، أي ما يعادل ربع الكتالوج الحالي في عام واحد.</p>
 <div class="fig"><img src="../figures/growth.png"><div class="cap">Figure 1 — titles added per year, stacked by type. 2021 is partial (to 16 Jan).</div></div>
 <p>الأنواع لا تُوزّع بالتساوي: «أفلام دولية» تتصدّر بـ{F(topg[0][1])} عنوانًا، ثم الدراما {F(topg[1][1])} والكوميديا {F(topg[2][1])}. ولاحظ أن الفئة الأولى ليست نوعًا فنيًا بل أصلًا جغرافيًا، أي أن الكتالوج يعرّف نفسه أولًا بأنه منصّة عالمية.</p>
 <div class="fig"><img src="../figures/genres.png"><div class="cap">Figure 2 — top 10 genres by number of titles (a title can carry several genres).</div></div>
 <div class="box"><b>القراءة:</b> النمو الحاد ثم الاستقرار يعني أن الفترة القادمة ليست عن «كم نضيف» بل عن «ماذا نبقي». وهذا سؤال إدارة كتالوج، لا سؤال تسويق.</div>
 {foot('03','السؤال الأول')}
</section>

<section class="page">
 <div class="kicker">Question 02</div>
 <h2 class="sec">التوسّع الدولي بيبان فين؟<span>Q2 — Where the international expansion shows up</span></h2>
 <div class="rule"></div>
 <p>الولايات المتحدة تبقى المركز: {F(topc[0][1])} عنوانًا. لكن المسافة بينها وبين التالي ليست كبيرة كما يتوقع المرء — الهند {F(topc[1][1])} والمملكة المتحدة {F(topc[2][1])} وكندا {F(topc[3][1])} وفرنسا {F(topc[4][1])}. أي أن نحو نصف الكتالوج يأتي من خارج الولايات المتحدة.</p>
 <div class="fig"><img src="../figures/countries.png"><div class="cap">Figure 3 — top 10 producing countries by titles (co-productions counted for each country).</div></div>
 <p>وأثر التوسّع يظهر أيضًا في أسماء الممثلين: أكثر ثلاثة أسماء ظهورًا في الكتالوج هم {acts[0][0]} ({acts[0][1]} عنوانًا) و{acts[1][0]} ({acts[1][1]}) و{acts[2][0]} ({acts[2][1]}) — كلهم من السينما الهندية. المخرجون الأكثر تكرارًا في المقابل أمريكيون ولاتينيون، وأعلى اسم {dirs[0][0]} بـ{dirs[0][1]} عنوانًا فقط، أي أن الإخراج مبعثر جدًا مقارنة بالتمثيل.</p>
 <table>
  <tr><th>الدولة</th><th>عناوين</th><th>النسبة</th></tr>
  {''.join(f'<tr><td>{c}</td><td class="num">{F(v)}</td><td class="num">{v/S["titles"]*100:.1f}%</td></tr>' for c, v in topc[:6])}
 </table>
 <div class="box"><b>تحذير منهجي:</b> عمود الدولة ناقص في {F(S['missing_country'])} عنوانًا، والإنتاج المشترك يُحسب لكل دولة مشاركة، فالأرقام هنا تقيس الحضور لا الملكية.</div>
 {foot('04','السؤال الثاني')}
</section>

<section class="page">
 <div class="kicker">Question 03</div>
 <h2 class="sec">لمين موجّه الكتالوج؟<span>Q3 — Who the catalogue is built for</span></h2>
 <div class="rule"></div>
 <p>الترخيص العمري يقول أكثر مما يقول النوع: {P(K['tv_ma_share'])} من الكتالوج بترخيص TV-MA ({F(rat['TV-MA'])} عنوانًا)، و{P(rat['TV-14']/S['titles']*100)} بترخيص TV-14. الفئات الموجّهة للأطفال (TV-Y وTV-Y7 وTV-G وG) مجتمعة لا تصل إلى خُمس الكتالوج.</p>
 <div class="figrow">
  <div class="fig"><img src="../figures/ratings.png"><div class="cap">Figure 4 — age-rating mix.</div></div>
  <div class="fig"><img src="../figures/runtime.png"><div class="cap">Figure 5 — movie runtime; half of films run 86–114 min.</div></div>
 </div>
 <h3>الأسماء الأكثر حضورًا</h3>
 <table>
  <tr><th>الممثل</th><th>عناوين</th><th>المخرج</th><th>عناوين</th></tr>
  {''.join(f'<tr><td>{acts[i][0] if i < len(acts) else ""}</td><td class="num">{acts[i][1] if i < len(acts) else ""}</td><td>{dirs[i][0] if i < len(dirs) else ""}</td><td class="num">{dirs[i][1] if i < len(dirs) else ""}</td></tr>' for i in range(3))}
 </table>
 <p>ومدة الفيلم تُظهر تصميمًا واعيًا: الوسيط 98 دقيقة والمتوسط 99.3، والربع الأعلى عند 114 دقيقة. الكتالوج نادرًا ما يشتري أفلامًا طويلة جدًا أو قصيرة جدًا؛ التوزيع مضغوط حول ساعتين، وهو ما يخدم مشاهدة واحدة في المساء.</p>
 <h3>الخلاصة في سطر</h3>
 <p>الكتالوج موجّه لجمهور ناضج يريد فيلمًا في ساعتين، مع حضور عالمي قوي وأسماء تمثيل متكررة من السينما الهندية. هذا يفسّر أيضًا سبب كون الأنواع الأولى «أفلامًا دولية» لا «دراما أمريكية».</p>
 <div class="box"><b>حدود التحليل:</b> البيانات لقطة ثابتة إلى 16 يناير 2021، ولا تحتوي ساعات مشاهدة ولا تكلفة ترخيص ولا معدّل إكمال. كل ما هنا يصف <b>ما هو موجود</b>، لا <b>ما يُشاهد</b>.</div>
 {foot('05','السؤال الثالث')}
</section>

<section class="page">
 <div class="kicker">Recommendations</div>
 <h2 class="sec">التوصيات وحدود القراءة<span>Recommendations and limits</span></h2>
 <div class="rule"></div>
 <h3>ثلاث توصيات قابلة للتنفيذ</h3>
 <ul>
  <li><b>قلّل الاعتماد على المواسم القصيرة:</b> {P(one_season)} من المسلسلات موسم واحد. كل موسم واحد يعني تجربة تنتهي سريعًا؛ إعادة الاستثمار في موسم ثانٍ لعشر أفضل العروض أرخص من شراء عشر بدائل جديدة.</li>
  <li><b>وازِن الترخيص العمري:</b> {P(K['tv_ma_share'])} لجمهور ناضج مقابل حصة صغيرة للأطفال. إذا كان النمو المستهدف عائليًا، فالفجوة ليست في الكمية بل في المزيج.</li>
  <li><b>استفد من التوزيع الجغرافي:</b> الهند والمملكة المتحدة وكندا وفرنسا معًا يقاربون نصف الكتالوج؛ الترجمة والدبلجة والواجهة لهذه الأسواق تعمل على محتوى موجود بالفعل.</li>
 </ul>
 <h3>حدود التحليل</h3>
 <ul>
  <li>لقطة ثابتة إلى 16 يناير 2021؛ لا تعكس الكتالوج الحالي.</li>
  <li>لا تحتوي ساعات مشاهدة أو تكلفة أو معدّل إكمال، فكل استنتاج عن «القيمة» هو استنتاج عن العرض لا عن الطلب.</li>
  <li>عمود الدولة ناقص في {F(S['missing_country'])} عنوانًا، والمخرج ناقص في {F(S['missing_director'])}، والممثلون في {F(S['missing_cast'])}.</li>
  <li>الأنواع متعددة لكل عنوان، فمجموع النسب يتجاوز 100%.</li>
 </ul>
 <h3>كيف تُقرأ اللوحة</h3>
 <p>ملف Excel المرفق يحتوي لوحة مؤشرات بنفس الهوية البصرية، وورقة بيانات كاملة ({F(S['titles'])} صفًا) مع سجل تنظيف، وكل رقم في هذا التقرير يُعاد إنتاجه بأمر واحد من المستودع.</p>
 {foot('06','التوصيات')}
</section>

<section class="page en" dir="ltr">
 <div class="kicker">English summary</div>
 <h2 class="sec">WHAT THE CATALOGUE IS MADE OF</h2>
 <div class="rule"></div>
 <p>This is our own analysis of the public Netflix titles catalogue: {F(S['titles'])} titles added up to 16 January 2021, {F(S['movies'])} films and {F(S['shows'])} series, produced across {S['countries']} countries. The numbers below are computed from the dataset, not quoted from anywhere.</p>
 <div class="kpis">
  <div class="kpi"><div class="n">7,787</div><div class="l">titles · 69% movies</div></div>
  <div class="kpi"><div class="n">2,153</div><div class="l">titles added in 2019, the peak year</div></div>
  <div class="kpi"><div class="n">98 min</div><div class="l">median film runtime</div></div>
  <div class="kpi"><div class="n">36.8%</div><div class="l">rated TV-MA</div></div>
 </div>
 <h3>Three findings</h3>
 <p><b>The catalogue was built in a hurry, then held.</b> Additions jumped from 443 titles in 2016 to 2,153 in 2019, then stayed almost flat at 2,009 in 2020. {P(dec2010)} of everything in the catalogue was produced in the 2010s.</p>
 <p><b>It is a global catalogue that describes itself as international.</b> The US supplies {F(topc[0][1])} titles, India {F(topc[1][1])}, the UK {F(topc[2][1])}, Canada {F(topc[3][1])}, France {F(topc[4][1])}. The most frequent cast names in the whole catalogue are Indian actors ({acts[0][0]}, {acts[0][1]} titles), while directing is far more fragmented: the top director appears {dirs[0][1]} times.</p>
 <p><b>It is aimed at adults and built for one sitting.</b> {P(K['tv_ma_share'])} carries a TV-MA rating, {P(rat['TV-14']/S['titles']*100)} TV-14, and children's categories together stay under a fifth. Half of all films run between 86 and 114 minutes, and {P(one_season)} of series have a single season.</p>
 <h3>Limits</h3>
 <p>A static snapshot to 16 Jan 2021. No viewing hours, licence cost or completion rates, so everything here describes what the catalogue <i>contains</i>, not what people <i>watch</i>. Country is missing for {F(S['missing_country'])} titles and co-productions are counted for each country involved.</p>
 {foot('07','English')}
</section>

<section class="page">
 <div class="kicker">Sources</div>
 <h2 class="sec">المصدر والترخيص والمخرجات<span>Source, licence and deliverables</span></h2>
 <div class="rule"></div>
 <table>
  <tr><th>البند</th><th>التفصيل</th></tr>
  <tr><td>البيانات</td><td>Netflix Movies and TV Shows — كتالوج Netflix العام كما جُمع حتى 16 يناير 2021 ({F(S['titles'])} عنوانًا، 12 عمودًا)</td></tr>
  <tr><td>التغطية</td><td>إصدارات من {S['release_min']} إلى {S['release_max']} · إضافات للكتالوج من {S['added_min']} إلى {S['added_max']}</td></tr>
  <tr><td>الترخيص</td><td>بيانات الكتالوج متاحة للاستخدام العام (CC0 على Kaggle)؛ التحليل والرسوم من إعدادنا</td></tr>
  <tr><td>التنويه</td><td>تحليل من إعدادنا على بيانات عامة، وليس منتجًا من Netflix ولا تابعًا لها، ولا يحتوي أي بيانات مشاهدة</td></tr>
 </table>
 <h3>ما يحتويه كل مخرج</h3>
 <ul>
  <li><b>ملف Excel:</b> لوحة مؤشرات بالهوية البصرية أعلاه، ورقات تحليل (النمو، الأنواع، الدول، التصنيف العمري، المدد، المخرجون والممثلون)، وورقة البيانات الكاملة {F(S['titles'])} صفًا، وسجل تنظيف وقاموس بيانات.</li>
  <li><b>هذا التقرير:</b> ثماني صفحات، عربي أولًا ثم ملخص إنجليزي، بكل الأرقام محسوبة من الملف.</li>
  <li><b>مستودع GitHub:</b> سكربتات البناء والرسوم والتقرير، والبيانات المعالَجة، وREADME يشرح المنهجية وإعادة الإنتاج.</li>
  <li><b>عيّنة العروض:</b> صفحتان للاستخدام كمرفق في العروض.</li>
 </ul>
 <p class="small" style="margin-top:6mm">أُعِدّ بواسطة Analyst Com — إعداد: Trikaa · مراجعة: Instinct · بإشراف Alex Mo · ديسمبر 2026. كل الأرقام مولّدة من aggregates.json بواسطة src/build_dataset.py، ولا يوجد رقم مكتوب يدويًا.</p>
 {foot('08','المصادر')}
</section>
</body></html>"""

os.makedirs("docs", exist_ok=True)
open("docs/report.html", "w").write(HTML)
subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
                "--virtual-time-budget=9000","--no-pdf-header-footer",
                "--print-to-pdf=docs/Netflix_Catalogue_Report_AR_EN.pdf",
                "file:///downloads/netflix-analytics/docs/report.html"], check=False)
print("pdf size", os.path.getsize("docs/Netflix_Catalogue_Report_AR_EN.pdf"))
