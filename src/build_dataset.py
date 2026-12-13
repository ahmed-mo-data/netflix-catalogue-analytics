"""Build the Netflix catalogue fact table and aggregates."""
import json, os, re
import pandas as pd

RAW = "data/raw/netflix_titles.csv"
OUT = "data/processed"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(RAW)
df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), format="%B %d, %Y", errors="coerce")
df["year_added"] = df["date_added"].dt.year
df["month_added"] = df["date_added"].dt.to_period("M").astype(str)
df["minutes"] = df["duration"].str.extract(r"^(\d+) min$").astype(float)
df["seasons"] = df["duration"].str.extract(r"^(\d+) Season").astype(float)
df["primary_country"] = df["country"].fillna("Unknown").str.split(",").str[0].str.strip()
df["n_countries"] = df["country"].fillna("").apply(lambda s: len([x for x in s.split(",") if x.strip()]))
df["primary_genre"] = df["listed_in"].fillna("Unknown").str.split(",").str[0].str.strip()

def explode(col, name):
    s = df[col].fillna("").apply(lambda v: [x.strip() for x in v.split(",") if x.strip()])
    return s.explode().rename(name)

genres = explode("listed_in", "genre").value_counts()
countries = explode("country", "country").value_counts()
cast = explode("cast", "actor").value_counts()
directors = explode("director", "director").value_counts()

df.to_csv(f"{OUT}/titles_fact.csv", index=False)
agg = {
    "scope": {
        "titles": int(len(df)),
        "movies": int((df.type == "Movie").sum()),
        "shows": int((df.type == "TV Show").sum()),
        "release_min": int(df.release_year.min()),
        "release_max": int(df.release_year.max()),
        "added_min": str(df.date_added.min().date()),
        "added_max": str(df.date_added.max().date()),
        "countries": int(countries.shape[0]),
        "genres": int(genres.shape[0]),
        "directors": int(directors.shape[0]),
        "cast_members": int(cast.shape[0]),
        "missing_country": int(df.country.isna().sum()),
        "missing_director": int(df.director.isna().sum()),
        "missing_cast": int(df.cast.isna().sum()),
        "missing_rating": int(df.rating.isna().sum()),
        "missing_date_added": int(df.date_added.isna().sum()),
    },
    "kpi": {
        "titles": int(len(df)),
        "movie_share": float((df.type == "Movie").mean() * 100),
        "avg_movie_minutes": float(df.minutes.mean()),
        "median_movie_minutes": float(df.minutes.median()),
        "avg_seasons": float(df.seasons.mean()),
        "added_last_full_year": int((df.year_added == 2019).sum()),
        "added_peak_year": int(df.year_added.value_counts().idxmax()),
        "added_peak_count": int(df.year_added.value_counts().max()),
        "top_country": countries.index[0],
        "top_country_titles": int(countries.iloc[0]),
        "top_genre": genres.index[0],
        "top_genre_titles": int(genres.iloc[0]),
        "tv_ma_share": float((df.rating == "TV-MA").mean() * 100),
    },
    "by_year_added": df.year_added.value_counts().sort_index().to_dict(),
    "by_release_year": df.release_year.value_counts().sort_index().to_dict(),
    "by_type_year_added": {str(k): v.to_dict() for k, v in df.groupby("type").year_added.value_counts().unstack(0).items()},
    "ratings": df.rating.fillna("Unrated").value_counts().to_dict(),
    "top_genres": genres.head(15).to_dict(),
    "genre_all": genres.to_dict(),
    "top_countries": countries.head(15).to_dict(),
    "top_directors": directors.head(15).to_dict(),
    "top_actors": cast.head(15).to_dict(),
    "month_added": df.month_added.value_counts().sort_index().to_dict(),
    "minutes_hist": df.minutes.dropna().astype(int).value_counts().sort_index().to_dict(),
    "seasons": df.seasons.value_counts().sort_index().to_dict(),
    "top_titles_by_country": {},
}
# decade mix
df["decade"] = (df.release_year // 10 * 10).astype(int)
agg["by_decade"] = df.decade.value_counts().sort_index().to_dict()
# genre x type
gt = df.assign(g=df.primary_genre).groupby(["g", "type"]).size().unstack(fill_value=0)
agg["primary_genre_type"] = gt.sort_values(gt.columns.tolist(), ascending=False).head(12).to_dict()
json.dump(agg, open(f"{OUT}/aggregates.json", "w"), ensure_ascii=False, indent=1, default=str)

print(json.dumps(agg["scope"], indent=1))
print(json.dumps(agg["kpi"], indent=1))
print("top countries:", list(countries.head(8).items()))
print("top genres:", list(genres.head(8).items()))
print("ratings:", dict(list(df.rating.fillna('Unrated').value_counts().items())[:6]))
print("added by year:", agg["by_year_added"])
print("minutes pct:", df.minutes.quantile([.25,.5,.75,.95]).round(1).to_dict())
print("seasons:", agg["seasons"])
