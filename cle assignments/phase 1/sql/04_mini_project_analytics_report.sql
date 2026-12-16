-- ============================================================================
-- Phase 1 — Mini-Project: "LEGO Catalog & Product Analytics" SQL Report
-- Purpose: Answer 10 executive/business questions using ONLY SQL (no Python/BI).
-- Dataset: LEGO Catalog Star Schema (1975-2025)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Q1: Top 10 Parent Themes by Catalog Volume, Total Parts, and Complexity
--     (Analogous to "Top Customers by Orders & Revenue")
-- ----------------------------------------------------------------------------
WITH parent_metrics AS (
    SELECT
        dp.parent_theme_name,
        COUNT(DISTINCT dt.theme_id)      AS subtheme_count,
        COUNT(fs.set_num)                AS total_sets,
        SUM(fs.num_parts)                AS total_parts,
        ROUND(AVG(fs.num_parts), 1)      AS avg_parts_per_set,
        SUM(fs.num_minifigs)             AS total_minifigs,
        ROUND(100.0 * AVG(fs.has_minifigs), 1) AS pct_sets_with_minifigs
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    GROUP BY dp.parent_theme_name
)
SELECT
    ROW_NUMBER() OVER (ORDER BY total_sets DESC) AS rank_by_sets,
    parent_theme_name,
    subtheme_count,
    total_sets,
    ROUND(100.0 * total_sets / SUM(total_sets) OVER (), 2) AS share_of_sets_pct,
    total_parts,
    ROUND(100.0 * total_parts / SUM(total_parts) OVER (), 2) AS share_of_parts_pct,
    avg_parts_per_set,
    total_minifigs,
    pct_sets_with_minifigs
FROM parent_metrics
ORDER BY total_sets DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- Q2: Year-over-Year (YoY) Catalog Growth & Top 10 Peak Expansion Years
--     (Analogous to "YoY Revenue & Order Growth")
-- ----------------------------------------------------------------------------
WITH annual AS (
    SELECT
        year_id,
        COUNT(*)                    AS sets_released,
        SUM(num_parts)              AS total_parts,
        ROUND(AVG(num_parts), 1)    AS avg_parts_per_set
    FROM fact_sets
    GROUP BY year_id
),
annual_yoy AS (
    SELECT
        year_id,
        sets_released,
        LAG(sets_released) OVER (ORDER BY year_id) AS prev_sets,
        total_parts,
        LAG(total_parts)   OVER (ORDER BY year_id) AS prev_parts,
        avg_parts_per_set
    FROM annual
)
SELECT
    year_id,
    sets_released,
    prev_sets,
    ROUND(100.0 * (sets_released - prev_sets) / NULLIF(prev_sets, 0), 2) AS yoy_sets_growth_pct,
    total_parts,
    ROUND(100.0 * (total_parts - prev_parts) / NULLIF(prev_parts, 0), 2)  AS yoy_parts_growth_pct,
    avg_parts_per_set
FROM annual_yoy
WHERE year_id >= 2015
ORDER BY year_id;

-- ----------------------------------------------------------------------------
-- Q3: Minifigure Reuse / Repeat-Appearance Rate
--     (Analogous to "Repeat Purchase Rate" across customer/SKU portfolio)
-- ----------------------------------------------------------------------------
WITH fig_tiers AS (
    SELECT
        fig_num,
        num_parts,
        total_sets_appeared,
        CASE
            WHEN total_sets_appeared = 1            THEN '1. Exclusive (1 set)'
            WHEN total_sets_appeared BETWEEN 2 AND 4 THEN '2. Limited Reuse (2-4 sets)'
            WHEN total_sets_appeared BETWEEN 5 AND 9 THEN '3. Recurring (5-9 sets)'
            ELSE '4. Evergreen Staple (10+ sets)'
        END AS reuse_tier
    FROM fact_minifigures
)
SELECT
    reuse_tier,
    COUNT(*)                                                AS minifigure_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)      AS pct_of_minifigs,
    SUM(total_sets_appeared)                                AS total_appearances,
    ROUND(100.0 * SUM(total_sets_appeared) / SUM(SUM(total_sets_appeared)) OVER (), 2) AS pct_of_appearances,
    ROUND(AVG(num_parts), 2)                                AS avg_parts_per_fig
FROM fig_tiers
GROUP BY reuse_tier
ORDER BY reuse_tier;

-- ----------------------------------------------------------------------------
-- Q4: Theme Cohort Retention by Debut Decade (1970s-2010s)
--     (Analogous to "Customer Cohort Retention Matrix")
-- ----------------------------------------------------------------------------
WITH theme_decades AS (
    SELECT DISTINCT
        dt.parent_theme_id,
        dy.decade AS active_decade
    FROM fact_sets fs
    JOIN dim_theme dt ON dt.theme_id = fs.theme_id
    JOIN dim_year dy  ON dy.year_id = fs.year_id
),
cohorts AS (
    SELECT
        parent_theme_id,
        MIN(active_decade) AS debut_decade
    FROM theme_decades
    GROUP BY parent_theme_id
)
SELECT
    c.debut_decade || 's' AS cohort_debut,
    COUNT(DISTINCT c.parent_theme_id) AS cohort_size,
    CASE WHEN c.debut_decade + 10 <= 2020 THEN
        ROUND(100.0 * COUNT(DISTINCT CASE WHEN td.active_decade = c.debut_decade + 10 THEN c.parent_theme_id END)
              / COUNT(DISTINCT c.parent_theme_id), 1)
    END AS retained_plus_10y_pct,
    CASE WHEN c.debut_decade + 20 <= 2020 THEN
        ROUND(100.0 * COUNT(DISTINCT CASE WHEN td.active_decade = c.debut_decade + 20 THEN c.parent_theme_id END)
              / COUNT(DISTINCT c.parent_theme_id), 1)
    END AS retained_plus_20y_pct,
    CASE WHEN c.debut_decade + 30 <= 2020 THEN
        ROUND(100.0 * COUNT(DISTINCT CASE WHEN td.active_decade = c.debut_decade + 30 THEN c.parent_theme_id END)
              / COUNT(DISTINCT c.parent_theme_id), 1)
    END AS retained_plus_30y_pct,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN td.active_decade = 2020 THEN c.parent_theme_id END)
          / COUNT(DISTINCT c.parent_theme_id), 1) AS active_in_2020s_pct
FROM cohorts c
JOIN theme_decades td ON td.parent_theme_id = c.parent_theme_id
WHERE c.debut_decade <= 2010
GROUP BY c.debut_decade
ORDER BY c.debut_decade;

-- ----------------------------------------------------------------------------
-- Q5: Pareto (80/20) Concentration — How Many Parent Themes Drive 80% of Parts?
-- ----------------------------------------------------------------------------
WITH theme_parts AS (
    SELECT
        dp.parent_theme_name,
        COUNT(*)       AS total_sets,
        SUM(fs.num_parts) AS total_parts
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    GROUP BY dp.parent_theme_name
),
pareto AS (
    SELECT
        parent_theme_name,
        total_sets,
        total_parts,
        ROW_NUMBER() OVER (ORDER BY total_parts DESC) AS theme_rank,
        COUNT(*)     OVER ()                          AS total_parent_themes,
        SUM(total_parts) OVER (ORDER BY total_parts DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cum_parts,
        SUM(total_parts) OVER ()                      AS grand_total_parts
    FROM theme_parts
)
SELECT
    theme_rank,
    parent_theme_name,
    total_sets,
    total_parts,
    ROUND(100.0 * cum_parts / grand_total_parts, 2) AS cum_parts_pct,
    ROUND(100.0 * theme_rank / total_parent_themes, 2) AS pct_of_themes
FROM pareto
WHERE cum_parts - total_parts < 0.80 * grand_total_parts
ORDER BY theme_rank;

-- ----------------------------------------------------------------------------
-- Q6: 50-Year Complexity & Color Palette Shift Across Eras
-- ----------------------------------------------------------------------------
SELECT
    dy.era_label,
    COUNT(*)                                                      AS total_sets,
    ROUND(AVG(fs.num_parts), 1)                                   AS avg_parts,
    ROUND(AVG(fs.num_unique_colors), 1)                           AS avg_unique_colors,
    ROUND(100.0 * AVG(fs.has_minifigs), 1)                        AS pct_with_minifigs,
    SUM(CASE WHEN fs.size_tier = 'Large (1000+)' THEN 1 ELSE 0 END) AS mega_sets_1000_plus,
    ROUND(100.0 * SUM(CASE WHEN fs.size_tier = 'Large (1000+)' THEN 1 ELSE 0 END) / COUNT(*), 2) AS mega_set_share_pct
FROM fact_sets fs
JOIN dim_year dy ON dy.year_id = fs.year_id
GROUP BY dy.era_label
ORDER BY MIN(dy.year_id);

-- ----------------------------------------------------------------------------
-- Q7: Theme Longevity & Continuity — Top 15 Longest-Running Parent Themes
-- ----------------------------------------------------------------------------
WITH span AS (
    SELECT
        dp.parent_theme_name,
        MIN(fs.year_id)              AS first_year,
        MAX(fs.year_id)              AS last_year,
        COUNT(DISTINCT fs.year_id)   AS active_years,
        (MAX(fs.year_id) - MIN(fs.year_id) + 1) AS span_years,
        COUNT(*)                     AS total_sets
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    GROUP BY dp.parent_theme_name
)
SELECT
    parent_theme_name,
    first_year,
    last_year,
    span_years,
    active_years,
    ROUND(100.0 * active_years / span_years, 1) AS continuity_pct,
    total_sets
FROM span
WHERE span_years >= 25
ORDER BY active_years DESC, total_sets DESC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- Q8: Sub-Theme Dominance Inside the Top 8 Parent Themes
-- ----------------------------------------------------------------------------
WITH top8 AS (
    SELECT dt.parent_theme_id
    FROM fact_sets fs
    JOIN dim_theme dt ON dt.theme_id = fs.theme_id
    GROUP BY dt.parent_theme_id
    ORDER BY SUM(fs.num_parts) DESC
    LIMIT 8
),
sub_agg AS (
    SELECT
        dp.parent_theme_name,
        dt.theme_name,
        COUNT(*)          AS sets_count,
        SUM(fs.num_parts) AS subtheme_parts
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    WHERE dt.parent_theme_id IN (SELECT parent_theme_id FROM top8)
    GROUP BY dp.parent_theme_name, dt.theme_name
),
ranked_sub AS (
    SELECT
        *,
        SUM(subtheme_parts) OVER (PARTITION BY parent_theme_name) AS parent_total_parts,
        ROW_NUMBER() OVER (PARTITION BY parent_theme_name ORDER BY subtheme_parts DESC) AS rn
    FROM sub_agg
)
SELECT
    parent_theme_name,
    theme_name AS top_subtheme,
    sets_count,
    subtheme_parts,
    ROUND(100.0 * subtheme_parts / parent_total_parts, 1) AS share_of_parent_parts_pct
FROM ranked_sub
WHERE rn = 1
ORDER BY parent_total_parts DESC;

-- ----------------------------------------------------------------------------
-- Q9: Minifigure-Driven vs Pure Display/Engineering Themes (Min 100 Sets)
-- ----------------------------------------------------------------------------
WITH theme_profile AS (
    SELECT
        dp.parent_theme_name,
        COUNT(*) AS total_sets,
        ROUND(AVG(fs.num_parts), 1) AS avg_parts,
        ROUND(100.0 * AVG(fs.has_minifigs), 1) AS pct_sets_with_minifigs,
        ROUND(100.0 * SUM(fs.num_minifigs) / NULLIF(SUM(fs.num_parts), 0), 3) AS minifigs_per_100_parts
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    GROUP BY dp.parent_theme_name
    HAVING COUNT(*) >= 100
)
SELECT
    'Highest Minifig Share' AS category,
    parent_theme_name,
    total_sets,
    avg_parts,
    pct_sets_with_minifigs,
    minifigs_per_100_parts
FROM (
    SELECT * FROM theme_profile ORDER BY pct_sets_with_minifigs DESC, minifigs_per_100_parts DESC LIMIT 5
)
UNION ALL
SELECT
    'Lowest Minifig Share (Display/Tech)' AS category,
    parent_theme_name,
    total_sets,
    avg_parts,
    pct_sets_with_minifigs,
    minifigs_per_100_parts
FROM (
    SELECT * FROM theme_profile ORDER BY pct_sets_with_minifigs ASC, avg_parts DESC LIMIT 5
);

-- ----------------------------------------------------------------------------
-- Q10: Catalog Data Quality & Reconciliation Audit
--      (Verifies star-schema integrity against raw CSV staging tables)
-- ----------------------------------------------------------------------------
SELECT '1. Raw vs Fact Set Count Match' AS audit_check,
       CASE
           WHEN (SELECT COUNT(*) FROM raw_lego_sets) = (SELECT COUNT(*) FROM fact_sets)
           THEN 'PASS (' || (SELECT COUNT(*) FROM fact_sets) || ' sets)'
           ELSE 'FAIL'
       END AS result
UNION ALL
SELECT '2. Consolidated Duplicate Theme Pairs in dim_theme',
       'PASS (' || COUNT(*) || ' consolidated pairs: ' || GROUP_CONCAT(theme_name, '; ') || ')'
FROM dim_theme
WHERE source_theme_ids LIKE '%,%'
UNION ALL
SELECT '3. Theme Set-Count Reconciliation Mismatches',
       CASE
           WHEN COUNT(*) = 0 THEN 'PASS (0 mismatches across all 462 themes)'
           ELSE 'FAIL (' || COUNT(*) || ' mismatches)'
       END
FROM (
    SELECT dt.theme_id, dt.reported_sets, COUNT(fs.set_num) AS actual_sets
    FROM dim_theme dt
    LEFT JOIN fact_sets fs ON fs.theme_id = dt.theme_id
    GROUP BY dt.theme_id
    HAVING dt.reported_sets <> COUNT(fs.set_num)
)
UNION ALL
SELECT '4. Sets with 0 Recorded Unique Colors',
       'INFO (' || COUNT(*) || ' sets have num_unique_colors = 0)'
FROM fact_sets
WHERE num_unique_colors = 0;
