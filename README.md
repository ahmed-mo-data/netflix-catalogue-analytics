# Netflix Catalogue Analytics — تحليل كتالوج نتفليكس

An end-to-end analysis of the public Netflix titles catalogue: **7,787 titles**, 5,377 films and
2,410 series, produced across 117 countries, added to the catalogue between 2008 and 16 January 2021.
A designed dashboard, a bilingual (Arabic / English) report, and every number reproducible from the
source file.

تحليل كامل لكتالوج Netflix العام: **7,787 عنوانًا**، منها 5,377 فيلمًا و2,410 مسلسلًا، من 117 دولة،
أُضيفت للكتالوج بين 2008 و16 يناير 2021. لوحة مؤشرات بتصميم كامل، وتقرير بالعربية والإنجليزية، وكل
رقم قابل لإعادة الإنتاج من الملف الأصلي.

> Our own analysis of public data. Not a Netflix product, not affiliated with Netflix, and it
> contains no viewing data. تحليل من إعدادنا على بيانات عامة، وليس منتجًا من Netflix ولا تابعًا لها.

---

## The three questions | الأسئلة الثلاثة

1. **What is the catalogue actually made of?** من إيه بيتكوّن الكتالوج فعلًا؟
2. **Where does the international expansion show up?** التوسّع الدولي بيبان فين؟
3. **Who is the catalogue built for?** لمين موجّه الكتالوج؟

## Headline findings | أهم النتائج

| # | Finding | النتيجة |
|---|---------|---------|
| 1 | The catalogue was built in a hurry, then held: 443 titles added in 2016, 2,153 in 2019, then almost flat at 2,009 in 2020 | الكتالوج انفجر بين 2016 و2019 ثم استقر: 443 عنوانًا في 2016 و2,153 في 2019 و2,009 في 2020 |
| 2 | 73.3% of the catalogue was produced in the 2010s (5,711 titles) | 73.3% من الكتالوج إنتاج العقد 2010–2019 |
| 3 | 69% films; 66.7% of all series have a single season | 69% أفلام، و66.7% من المسلسلات موسم واحد |
| 4 | Global, not American: US 3,297 titles, India 990, UK 723, Canada 412, France 349 | عالمي لا أمريكي: 3,297 / 990 / 723 / 412 / 349 |
| 5 | The most frequent cast names are Indian actors (Anupam Kher 42 titles, Shah Rukh Khan 35) while directing is fragmented (top director 21 titles) | أكثر الأسماء حضورًا من السينما الهندية، والإخراج مبعثر |
| 6 | Aimed at adults: 36.8% TV-MA, 24.8% TV-14; children's categories together stay under a fifth | موجّه لجمهور ناضج: 36.8% TV-MA |
| 7 | Built for one sitting: median film 98 min, half of all films 86–114 min | الوسيط 98 دقيقة، ونصف الأفلام بين 86 و114 |

## Repository structure | هيكل المستودع

```
├── src/
│   ├── build_dataset.py   # cleaning + aggregates -> data/processed/
│   ├── make_figures.py    # the dark-theme charts used by the report and dashboard
│   ├── build_excel.py     # the workbook with the designed dashboard
│   ├── build_report.py    # HTML -> PDF (headless Chrome) -> docs/
│   └── build_sample.py    # the 2-page offer sample
├── dashboard.html         # the 1600x900 dashboard composition (renders the figures)
├── sql/queries.sql        # the SQL behind each headline number
├── data/raw/              # netflix_titles.csv (not committed, see Data)
├── data/processed/        # titles_fact.csv + aggregates.json (rebuilt by build_dataset.py)
├── figures/               # chart PNGs + dashboard_preview.png
├── reports/               # the Excel workbook
├── docs/                  # the bilingual PDF report
└── assets/fonts/          # Bebas Neue, Inter, IBM Plex Sans Arabic (all open licences)
```

## Reproduce | إعادة الإنتاج

```bash
pip install -r requirements.txt
# put netflix_titles.csv in data/raw/ (see Data below)
python src/build_dataset.py    # -> data/processed/
python src/make_figures.py     # -> figures/
python src/build_excel.py      # -> reports/Netflix_Catalogue_Analytics.xlsx
python src/build_report.py     # -> docs/Netflix_Catalogue_Report_AR_EN.pdf (needs google-chrome)
```

Nothing is typed by hand: every figure in the report and the workbook is read from
`data/processed/aggregates.json`, which `build_dataset.py` regenerates from the CSV.

## Data & licence | البيانات والترخيص

* **Dataset:** *Netflix Movies and TV Shows*, compiled by Shivam Bansal, published on Kaggle as
  [`shivamb/netflix-shows`](https://www.kaggle.com/datasets/shivamb/netflix-shows), collected from
  the third-party search engine Flixable. This project uses the identical file as distributed by the
  [TidyTuesday 2021-04-20](https://github.com/rfordatascience/tidytuesday/tree/main/data/2021/2021-04-20)
  mirror. Check the Kaggle page for the dataset's current licence terms before commercial use.
* **Snapshot:** the catalogue as collected up to **16 January 2021**. It is not live Netflix data and
  does not describe today's catalogue.
* **Not included:** the raw CSV is not committed (see `.gitignore`); the processed tables are rebuilt
  by `src/build_dataset.py`.
* **Our work:** the cleaning, the aggregates, the figures, the dashboard design, the report and the
  SQL are ours. Fonts: Bebas Neue (OFL), Inter (OFL), IBM Plex Sans Arabic (OFL).

## Deliverables | المخرجات

| File | What it is |
|------|------------|
| `reports/Netflix_Catalogue_Analytics.xlsx` | 9 sheets: designed dashboard, the full 7,787-row table, growth, genres, countries, ratings, runtimes, cleaning log, data dictionary |
| `docs/Netflix_Catalogue_Report_AR_EN.pdf` | 8-page bilingual report: cover, executive summary, one page per question, recommendations and limits, English summary, sources |
| `docs/Netflix_Sample_Kafiil.pdf` | 2-page offer sample: dashboard shot, three findings, what the project contains |
| `dashboard.html` + `figures/dashboard_preview.png` | the dashboard composition and its render |

---

**Analyst Com** — إعداد: Trikaa · مراجعة: Instinct · بإشراف Alex Mo · ديسمبر 2026
