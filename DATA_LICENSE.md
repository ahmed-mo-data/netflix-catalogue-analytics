# Data note

**Dataset:** Netflix Movies and TV Shows
**Compiled by:** Shivam Bansal, published on Kaggle as `shivamb/netflix-shows`
**Collected from:** Flixable, a third-party Netflix search engine
**Mirror used here:** TidyTuesday, week 2021-04-20
(`data/2021/2021-04-20/netflix_titles.csv`)
**Snapshot:** catalogue as collected up to 16 January 2021 · 7,787 titles · 12 columns

## Terms

Check the Kaggle dataset page for the licence currently attached to the dataset. This repository does
not redistribute the raw file: `data/raw/` is git-ignored and the processed tables are rebuilt from
the CSV by `src/build_dataset.py`.

The analysis code, the figures, the dashboard and the report are our own work under the MIT licence
(see `LICENSE`).

## What this dataset is not

It is a static snapshot of catalogue metadata (title, type, director, cast, country, date added,
release year, rating, duration, genres, description). It contains **no viewing hours, no completion
rates, no licence costs and no revenue**, so nothing in this project measures what people watch. It
measures what the catalogue contains.
