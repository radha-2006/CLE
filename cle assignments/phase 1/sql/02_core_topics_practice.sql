-- ============================================================================
-- Phase 1 — Script 02: Core SQL Topics Practice
-- Topics: Basics, Joins (INNER/LEFT/RIGHT/FULL/SELF/CROSS),
--         Subqueries (Correlated & Non-Correlated), CTEs & Recursive CTEs,
--         Set Operations (UNION, UNION ALL, INTERSECT, EXCEPT)
-- Dataset: LEGO Catalog Star Schema (1975-2025)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- SECTION 1: BASICS (SELECT, WHERE, DISTINCT, GROUP BY, HAVING, ORDER BY)
-- ----------------------------------------------------------------------------

-- Q1.1: Distinct decades & eras present in the catalog
SELECT DISTINCT
    decade,
    era_label
FROM dim_year
ORDER BY decade;

-- Q1.2: Parent themes with >= 200 sets and avg >= 300 parts since 2010
SELECT
    dp.parent_theme_name,
    COUNT(*)                        AS total_sets,
    ROUND(AVG(fs.num_parts), 1)     AS avg_parts,
    MAX(fs.num_parts)               AS max_parts,
    SUM(fs.num_minifigs)            AS total_minifigs
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.year_id >= 2010
GROUP BY dp.parent_theme_name
HAVING COUNT(*) >= 200
   AND AVG(fs.num_parts) >= 300
ORDER BY avg_parts DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- SECTION 2: JOINS (INNER, LEFT, RIGHT, FULL OUTER, SELF, CROSS)
-- ----------------------------------------------------------------------------

-- Q2.1: INNER JOIN — Top 10 largest sets with full theme hierarchy & era
SELECT
    fs.set_num,
    fs.set_name,
    fs.year_id,
    dy.era_label,
    dp.parent_theme_name,
    dt.theme_name,
    fs.num_parts
FROM fact_sets fs
INNER JOIN dim_year dy         ON dy.year_id = fs.year_id
INNER JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
INNER JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
ORDER BY fs.num_parts DESC
LIMIT 10;

-- Q2.2: LEFT JOIN — Preserve all years 1995-2025 for 'Harry Potter' sets,
--       exposing hiatus years with 0 releases (e.g., 2006, 2008-2009, 2012-2017)
SELECT
    dy.year_id,
    COUNT(hp.set_num)                AS harry_potter_sets,
    COALESCE(SUM(hp.num_parts), 0)   AS total_parts
FROM dim_year dy
LEFT JOIN (
    SELECT fs.set_num, fs.year_id, fs.num_parts
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    WHERE dp.parent_theme_name = 'Harry Potter'
) hp ON hp.year_id = dy.year_id
WHERE dy.year_id BETWEEN 2000 AND 2025
GROUP BY dy.year_id
ORDER BY dy.year_id;

-- Q2.3: RIGHT JOIN — Equivalent pattern reversing table order (SQLite 3.39+ / PostgreSQL)
--       Checks every size_tier in 2025 vs 1975 sets
SELECT
    dy.year_id,
    COUNT(fs.set_num) AS large_sets_count
FROM fact_sets fs
RIGHT JOIN dim_year dy
    ON dy.year_id = fs.year_id
   AND fs.num_parts >= 1000
WHERE dy.year_id IN (1975, 1985, 1995, 2005, 2015, 2025)
GROUP BY dy.year_id
ORDER BY dy.year_id;

-- Q2.4: FULL OUTER JOIN — Compare parent themes active in the 1980s vs 2020s
--       Shows retired-only, modern-only, and multi-era themes in one query
WITH t_1980s AS (
    SELECT dp.parent_theme_name, COUNT(*) AS sets_1980s
    FROM fact_sets fs
    JOIN dim_year dy         ON dy.year_id = fs.year_id
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    WHERE dy.decade = 1980
    GROUP BY dp.parent_theme_name
),
t_2020s AS (
    SELECT dp.parent_theme_name, COUNT(*) AS sets_2020s
    FROM fact_sets fs
    JOIN dim_year dy         ON dy.year_id = fs.year_id
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    WHERE dy.decade = 2020
    GROUP BY dp.parent_theme_name
)
SELECT
    COALESCE(a.parent_theme_name, b.parent_theme_name) AS parent_theme,
    COALESCE(a.sets_1980s, 0)                          AS sets_1980s,
    COALESCE(b.sets_2020s, 0)                          AS sets_2020s,
    CASE
        WHEN a.parent_theme_name IS NOT NULL AND b.parent_theme_name IS NOT NULL THEN 'Active Both Eras'
        WHEN a.parent_theme_name IS NOT NULL THEN '1980s Only (Retired/Renamed)'
        ELSE '2020s Only (Modern)'
    END AS lifecycle_status
FROM t_1980s a
FULL OUTER JOIN t_2020s b
  ON a.parent_theme_name = b.parent_theme_name
ORDER BY (COALESCE(a.sets_1980s, 0) + COALESCE(b.sets_2020s, 0)) DESC
LIMIT 20;

-- Q2.5: SELF JOIN — Detect ambiguous theme names that exist under DIFFERENT
--       parent themes (demonstrating why joining on theme_name alone is unsafe)
SELECT
    t1.theme_name,
    p1.parent_theme_name AS parent_theme_a,
    t1.reported_sets     AS sets_a,
    p2.parent_theme_name AS parent_theme_b,
    t2.reported_sets     AS sets_b
FROM dim_theme t1
JOIN dim_theme t2
  ON t1.theme_name = t2.theme_name
 AND t1.theme_id < t2.theme_id
JOIN dim_parent_theme p1 ON p1.parent_theme_id = t1.parent_theme_id
JOIN dim_parent_theme p2 ON p2.parent_theme_id = t2.parent_theme_id
ORDER BY (t1.reported_sets + t2.reported_sets) DESC
LIMIT 15;

-- Q2.6: CROSS JOIN — Build a complete Decade x Size Tier matrix so missing
--       combinations (e.g., 1970s Large 1000+ sets) explicitly appear as 0
WITH decades AS (
    SELECT DISTINCT decade FROM dim_year
),
tiers(size_tier) AS (
    SELECT 'Micro (<50)'
    UNION ALL SELECT 'Small (50-249)'
    UNION ALL SELECT 'Medium (250-999)'
    UNION ALL SELECT 'Large (1000+)'
)
SELECT
    d.decade,
    t.size_tier,
    COUNT(fs.set_num) AS set_count
FROM decades d
CROSS JOIN tiers t
LEFT JOIN dim_year dy
  ON dy.decade = d.decade
LEFT JOIN fact_sets fs
  ON fs.year_id = dy.year_id
 AND fs.size_tier = t.size_tier
GROUP BY d.decade, t.size_tier
ORDER BY d.decade, t.size_tier;

-- ----------------------------------------------------------------------------
-- SECTION 3: SUBQUERIES (NON-CORRELATED & CORRELATED) & RECURSIVE CTEs
-- ----------------------------------------------------------------------------

-- Q3.1: Non-correlated subquery — Sets with > 5x the global average part count
SELECT
    set_num,
    set_name,
    year_id,
    num_parts,
    (SELECT ROUND(AVG(num_parts), 1) FROM fact_sets) AS global_avg_parts
FROM fact_sets
WHERE num_parts > 5 * (SELECT AVG(num_parts) FROM fact_sets)
ORDER BY num_parts DESC
LIMIT 10;

-- Q3.2: Correlated subquery — Sets whose part count is at least 3x the average
--       of their OWN parent theme across all years
SELECT
    fs.set_num,
    fs.set_name,
    dp.parent_theme_name,
    fs.year_id,
    fs.num_parts
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.num_parts >= 3.0 * (
    SELECT AVG(fs2.num_parts)
    FROM fact_sets fs2
    JOIN dim_theme dt2 ON dt2.theme_id = fs2.theme_id
    WHERE dt2.parent_theme_id = dt.parent_theme_id
)
  AND fs.num_parts >= 2500
ORDER BY fs.num_parts DESC
LIMIT 12;

-- Q3.3: Recursive CTE — Generate 5-year cohort buckets (1975-2025) and
--       aggregate catalog growth per bucket without hardcoding buckets
WITH RECURSIVE five_year_buckets(start_yr, end_yr) AS (
    SELECT 1975, 1979
    UNION ALL
    SELECT end_yr + 1, MIN(end_yr + 5, 2025)
    FROM five_year_buckets
    WHERE end_yr < 2025
)
SELECT
    b.start_yr || '-' || b.end_yr   AS period,
    COUNT(fs.set_num)                AS total_sets,
    ROUND(AVG(fs.num_parts), 1)      AS avg_parts,
    ROUND(AVG(fs.num_minifigs), 2)   AS avg_minifigs,
    MAX(fs.num_parts)                AS largest_set_parts
FROM five_year_buckets b
LEFT JOIN fact_sets fs
  ON fs.year_id BETWEEN b.start_yr AND b.end_yr
GROUP BY b.start_yr, b.end_yr
ORDER BY b.start_yr;

-- ----------------------------------------------------------------------------
-- SECTION 4: SET OPERATIONS (UNION, UNION ALL, INTERSECT, EXCEPT)
-- ----------------------------------------------------------------------------

-- Q4.1: UNION vs UNION ALL — Compare distinct vs total parent themes in 1975 vs 2025
SELECT 'UNION (distinct parent themes across 1975 & 2025)' AS metric, COUNT(*) AS cnt
FROM (
    SELECT dt.parent_theme_id FROM fact_sets fs JOIN dim_theme dt ON dt.theme_id = fs.theme_id WHERE fs.year_id = 1975
    UNION
    SELECT dt.parent_theme_id FROM fact_sets fs JOIN dim_theme dt ON dt.theme_id = fs.theme_id WHERE fs.year_id = 2025
)
UNION ALL
SELECT 'UNION ALL (sum of active parent themes in 1975 + 2025)', COUNT(*)
FROM (
    SELECT dt.parent_theme_id FROM fact_sets fs JOIN dim_theme dt ON dt.theme_id = fs.theme_id WHERE fs.year_id = 1975
    UNION ALL
    SELECT dt.parent_theme_id FROM fact_sets fs JOIN dim_theme dt ON dt.theme_id = fs.theme_id WHERE fs.year_id = 2025
);

-- Q4.2: INTERSECT — Enduring parent themes active in BOTH 1975-1979 AND 2020-2025
SELECT dp.parent_theme_name AS enduring_parent_theme
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.year_id BETWEEN 1975 AND 1979
INTERSECT
SELECT dp.parent_theme_name
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.year_id BETWEEN 2020 AND 2025
ORDER BY enduring_parent_theme;

-- Q4.3: EXCEPT — Classic parent themes active in 1975-1985 that did NOT
--       appear in 2015-2025
SELECT dp.parent_theme_name AS retired_classic_parent_theme
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.year_id BETWEEN 1975 AND 1985
EXCEPT
SELECT dp.parent_theme_name
FROM fact_sets fs
JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
WHERE fs.year_id BETWEEN 2015 AND 2025
ORDER BY retired_classic_parent_theme
LIMIT 20;
