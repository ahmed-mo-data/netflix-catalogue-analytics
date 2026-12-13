"""Netflix catalogue workbook: designed dashboard sheet + native themed charts."""
import json, os
import pandas as pd
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

A = json.load(open("data/processed/aggregates.json"))
K, S = A["kpi"], A["scope"]
fact = pd.read_csv("data/processed/titles_fact.csv")
os.makedirs("reports", exist_ok=True)

DARK = "0B0B0F"; PANEL = "12151C"; RED = "E50914"; GOLD = "F5C518"; TEAL = "46D9C4"
INK = "E9EBF2"; MUTE = "7E8698"
F = lambda v: f"{v:,.0f}"

wb = Workbook()

def sheet(name, tab=RED):
    ws = wb.create_sheet(name)
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab
    return ws

# ---------------------------------------------------------------- dashboard
d = wb.active
d.title = "لوحة المؤشرات"
d.sheet_view.rightToLeft = True
d.sheet_view.showGridLines = False
d.sheet_properties.tabColor = RED
for r in range(1, 46):
    for c in range(1, 24):
        d.cell(row=r, column=c).fill = PatternFill("solid", fgColor=DARK)
for c in range(1, 24):
    d.column_dimensions[get_column_letter(c)].width = 9.5
for r in range(1, 46):
    d.row_dimensions[r].height = 16

d.page_setup.orientation = "landscape"
d.page_setup.paperSize = d.PAPERSIZE_A4
d.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
d.page_setup.fitToWidth = 1
d.page_setup.fitToHeight = 1
d.print_area = "A1:T47"
d.sheet_view.zoomScale = 85

img = XLImage("figures/dashboard_preview.png")
img.width = 1330; img.height = 748
d.add_image(img, "A1")
d.merge_cells("A46:T47")
c = d.cell(row=46, column=1, value="تحليل كتالوج Netflix · 7,787 عنوانًا · لقطة حتى 16 يناير 2021 · تحليل من إعدادنا على بيانات عامة، وليس منتجًا من Netflix")
c.font = Font(name="Arial", size=10, color=MUTE)
c.alignment = Alignment(horizontal="right", vertical="center")

# ---------------------------------------------------------------- data
def table(ws, df, start=1, widths=None, title=None):
    r0 = start
    if title:
        ws.merge_cells(start_row=r0, start_column=1, end_row=r0, end_column=len(df.columns))
        c = ws.cell(row=r0, column=1, value=title)
        c.font = Font(name="Arial", size=13, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=DARK)
        c.alignment = Alignment(horizontal="right", vertical="center")
        ws.row_dimensions[r0].height = 26
        r0 += 1
    for j, col in enumerate(df.columns, start=1):
        c = ws.cell(row=r0, column=j, value=str(col))
        c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1B1F29")
        c.alignment = Alignment(horizontal="center", vertical="center")
        if widths:
            ws.column_dimensions[get_column_letter(j)].width = widths[j-1]
    for i, row in enumerate(df.itertuples(index=False), start=1):
        for j, v in enumerate(row, start=1):
            c = ws.cell(row=r0 + i, column=j, value=(v.item() if hasattr(v, "item") else v))
            c.font = Font(name="Arial", size=9)
    return r0

ws = sheet("البيانات", TEAL)
cols = ["show_id","type","title","director","country","date_added","release_year","rating","duration","primary_genre","minutes","seasons","primary_country"]
table(ws, fact[cols].head(8000), widths=[9,10,42,26,22,14,8,9,12,26,8,8,18],
      title=f"جدول العناوين الكامل — {F(len(fact))} صفًا")
ws.freeze_panes = "A3"

# ---------------------------------------------------------------- analysis sheets
def themed(ws, title_ar, sub_ar):
    ws.merge_cells("A1:H1")
    c = ws.cell(row=1, column=1, value=title_ar)
    c.font = Font(name="Arial", size=15, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK); c.alignment = Alignment(horizontal="right", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:H2")
    c = ws.cell(row=2, column=1, value=sub_ar)
    c.font = Font(name="Arial", size=9.5, color=MUTE); c.alignment = Alignment(horizontal="right")

# growth
g = pd.DataFrame({"السنة": list(map(lambda x: int(float(x)), A["by_year_added"].keys())),
                  "عناوين مضافة": list(A["by_year_added"].values())})
ws = sheet("النمو", RED)
themed(ws, "العناوين المضافة سنويًا", "2021 جزئية حتى 16 يناير · المصدر: تاريخ الإضافة في الكتالوج")
r = table(ws, g, start=4, widths=[10, 16])
ch = LineChart(); ch.title = "العناوين المضافة سنويًا"
ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=4+len(g)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=6, max_row=4+len(g)))
ch.series[0].graphicalProperties.line.solidFill = RED
ch.series[0].graphicalProperties.line.width = 28000
ch.height, ch.width = 9, 20; ch.legend = None
ws.add_chart(ch, "D4")

# genres
gen = pd.DataFrame({"النوع": list(A["top_genres"].keys()), "عناوين": list(A["top_genres"].values())})
ws = sheet("الأنواع", GOLD)
themed(ws, "أهم الأنواع", "العنوان قد يحمل أكثر من نوع، فالمجموع يتجاوز 100%")
table(ws, gen, start=4, widths=[34, 12])
ch = BarChart(); ch.type = "bar"; ch.title = "أهم 15 نوعًا"
ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=4+len(gen)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=6, max_row=4+len(gen)))
ch.series[0].graphicalProperties.solidFill = RED
ch.height, ch.width = 10, 18; ch.legend = None
ws.add_chart(ch, "D4")

# countries
cou = pd.DataFrame({"الدولة": list(A["top_countries"].keys()), "عناوين": list(A["top_countries"].values())})
ws = sheet("الدول", GOLD)
themed(ws, "أكبر الدول المنتجة", "الإنتاج المشترك يُحسب لكل دولة مشاركة · الدولة ناقصة في 507 عنوانًا")
table(ws, cou, start=4, widths=[24, 12])
ch = BarChart(); ch.type = "bar"; ch.title = "أكبر 15 دولة"
ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=4+len(cou)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=6, max_row=4+len(cou)))
ch.series[0].graphicalProperties.solidFill = GOLD
ch.height, ch.width = 10, 18; ch.legend = None
ws.add_chart(ch, "D4")

# ratings
rat = pd.DataFrame({"التصنيف": list(A["ratings"].keys())[:10], "عناوين": list(A["ratings"].values())[:10]})
ws = sheet("التصنيف العمري", TEAL)
themed(ws, "التصنيف العمري", "TV-MA وحده 36.8% من الكتالوج")
table(ws, rat, start=4, widths=[14, 12])
ch = PieChart(); ch.title = "توزيع التصنيف العمري"
ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=4+len(rat)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=6, max_row=4+len(rat)))
ch.dataLabels = DataLabelList(); ch.dataLabels.showPercent = True
ch.height, ch.width = 10, 14
ws.add_chart(ch, "D4")

# runtime
m = pd.DataFrame(sorted(((int(float(k)), v) for k, v in A["minutes_hist"].items())), columns=["دقائق", "عدد الأفلام"])
m = m[(m["دقائق"] >= 40) & (m["دقائق"] <= 200)]
ws = sheet("مدد الأفلام", TEAL)
themed(ws, "توزيع مدد الأفلام", "الوسيط 98 دقيقة · المتوسط 99.3 · نصف الأفلام بين 86 و114")
table(ws, m, start=4, widths=[10, 14])
ch = BarChart(); ch.type = "col"; ch.title = "توزيع مدد الأفلام (دقائق)"
ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=4+len(m)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=6, max_row=4+len(m)))
ch.series[0].graphicalProperties.solidFill = TEAL
ch.height, ch.width = 10, 20; ch.legend = None
ws.add_chart(ch, "D4")

# cleaning log + dictionary
ws = sheet("سجل التنظيف", MUTE)
log = pd.DataFrame([
    ("تحميل الملف الأصلي", S["titles"], S["titles"], "12 عمودًا، 7,787 صفًا"),
    ("تحويل تاريخ الإضافة", S["titles"], S["titles"], "نص إنجليزي إلى تاريخ؛ 10 قيم ناقصة"),
    ("استخراج المدة", S["titles"], S["titles"], "دقائق للأفلام ومواسم للمسلسلات"),
    ("تقسيم الدولة الأولى", S["titles"], S["titles"], f"{S['missing_country']} عنوانًا بلا دولة → Unknown"),
    ("تقسيم النوع الأول", S["titles"], S["titles"], "النوع الأساسي من قائمة الأنواع"),
    ("تفجير الأنواع والدول والممثلين", S["titles"], S["titles"], "جداول مساعدة للعدّ"),
], columns=["الخطوة", "الصفوف قبل", "الصفوف بعد", "ملاحظة"])
table(ws, log, start=1, widths=[30, 12, 12, 46], title="سجل التنظيف")

ws = sheet("قاموس البيانات", MUTE)
dic = pd.DataFrame([
    ("show_id", "معرّف العنوان في الكتالوج"),
    ("type", "Movie أو TV Show"),
    ("title", "اسم العنوان"),
    ("director", "المخرج (ناقص في 2,389 عنوانًا)"),
    ("cast", "الممثلون مفصولين بفواصل"),
    ("country", "دولة الإنتاج (ناقصة في 507)"),
    ("date_added", "تاريخ الإضافة للكتالوج"),
    ("release_year", "سنة الإنتاج"),
    ("rating", "التصنيف العمري"),
    ("duration", "دقائق للأفلام، مواسم للمسلسلات"),
    ("listed_in", "الأنواع"),
    ("minutes", "مدة الفيلم بالدقائق (محسوبة)"),
    ("seasons", "عدد المواسم (محسوب)"),
    ("primary_country", "أول دولة في القائمة (محسوبة)"),
    ("primary_genre", "أول نوع في القائمة (محسوب)"),
], columns=["العمود", "الوصف"])
table(ws, dic, start=1, widths=[22, 60], title="قاموس البيانات")

wb.save("reports/Netflix_Catalogue_Analytics.xlsx")
print("saved", os.path.getsize("reports/Netflix_Catalogue_Analytics.xlsx")//1024, "KB")
print(wb.sheetnames)
