-- Netflix catalogue — the SQL behind every headline number.
-- Load data/processed/titles_fact.csv as a table named `titles` to run these.

-- 0. Sanity
SELECT COUNT(*) AS titles,
       SUM(type = 'Movie') AS movies,
       SUM(type = 'TV Show') AS shows,
       MIN(release_year) AS first_release,
       MAX(release_year) AS last_release
FROM titles;

-- 1. Titles added per year (the growth curve)
SELECT year_added, COUNT(*) AS titles
FROM titles
WHERE year_added IS NOT NULL
GROUP BY 1 ORDER BY 1;

-- 2. Movie vs series split and the single-season share
SELECT type,
       COUNT(*) AS titles,
       ROUND(AVG(minutes), 1) AS avg_minutes,
       ROUND(AVG(seasons), 2) AS avg_seasons
FROM titles GROUP BY 1;

SELECT ROUND(100.0 * SUM(CASE WHEN seasons = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS one_season_pct
FROM titles WHERE type = 'TV Show' AND seasons IS NOT NULL;

-- 3. Age-rating mix
SELECT rating, COUNT(*) AS titles,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM titles), 1) AS share_pct
FROM titles GROUP BY 1 ORDER BY titles DESC;

-- 4. Countries (co-productions counted per country: explode the column first)
WITH split AS (
  SELECT TRIM(value) AS country
  FROM titles, json_each('["' || REPLACE(COALESCE(country,''), ',', '","') || '"]')
)
SELECT country, COUNT(*) AS titles
FROM split WHERE country <> '' AND country <> 'Unknown'
GROUP BY 1 ORDER BY titles DESC LIMIT 15;

-- 5. Genres
WITH split AS (
  SELECT TRIM(value) AS genre
  FROM titles, json_each('["' || REPLACE(COALESCE(listed_in,''), ',', '","') || '"]')
)
SELECT genre, COUNT(*) AS titles FROM split
WHERE genre <> '' GROUP BY 1 ORDER BY titles DESC LIMIT 15;

-- 6. Decade of production
SELECT (release_year / 10) * 10 AS decade, COUNT(*) AS titles
FROM titles GROUP BY 1 ORDER BY 1;

-- 7. Runtime profile of films
SELECT ROUND(AVG(minutes), 1) AS avg_minutes,
       MIN(minutes) AS shortest, MAX(minutes) AS longest
FROM titles WHERE type = 'Movie' AND minutes IS NOT NULL;
