-- ============================================================================
-- Phase 1 — Script 03: Hands-On Activity #4 — 10 Window-Function Queries
-- Covers: ROW_NUMBER(), RANK(), DENSE_RANK(), LAG(), LEAD(), Running Totals,
--         Moving Averages, FIRST_VALUE()/LAST_VALUE(), NTILE(), PERCENT_RANK()
-- Dataset: LEGO Catalog Star Schema (1975-2025)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- WF-01: ROW_NUMBER() — "3rd Largest Set per Parent Theme"
-- (Direct analogy to "3rd highest order per customer" in the roadmap)
-- ----------------------------------------------------------------------------
WITH ranked_sets AS (
    SELECT
        dp.parent_theme_name,
        fs.set_num,
        fs.set_name,
        fs.year_id,
        fs.num_parts,
        ROW_NUMBER() OVER (
            PARTITION BY dp.parent_theme_id
            ORDER BY fs.num_parts DESC, fs.year_id DESC, fs.set_num ASC
        ) AS rn
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
)
SELECT
    parent_theme_name,
    set_num,
    set_name,
    year_id,
    num_parts AS third_largest_parts
FROM ranked_sets
WHERE rn = 3
ORDER BY num_parts DESC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- WF-02: RANK() vs DENSE_RANK() — Top Minifigures by Set Appearances
--        within Part-Count Complexity Buckets (highlighting tie handling)
-- ----------------------------------------------------------------------------
WITH fig_buckets AS (
    SELECT
        fig_num,
        fig_name,
        num_parts,
        total_sets_appeared,
        CASE
            WHEN num_parts <= 4 THEN 'Simple (2-4 parts)'
            WHEN num_parts <= 8 THEN 'Standard (5-8 parts)'
            ELSE 'Detailed (9+ parts)'
        END AS complexity_bucket
    FROM fact_minifigures
),
ranked_figs AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY complexity_bucket
            ORDER BY total_sets_appeared DESC
        ) AS rnk,
        DENSE_RANK() OVER (
            PARTITION BY complexity_bucket
            ORDER BY total_sets_appeared DESC
        ) AS dense_rnk
    FROM fig_buckets
)
SELECT
    complexity_bucket,
    rnk,
    dense_rnk,
    fig_num,
    fig_name,
    num_parts,
    total_sets_appeared
FROM ranked_figs
WHERE dense_rnk <= 3
ORDER BY complexity_bucket, dense_rnk, fig_num;

-- ----------------------------------------------------------------------------
-- WF-03: LAG() — Year-over-Year (YoY) Catalog & Part Volume Growth (2010-2025)
-- ----------------------------------------------------------------------------
WITH yearly_stats AS (
    SELECT
        year_id,
        COUNT(*)       AS sets_released,
        SUM(num_parts) AS total_parts
    FROM fact_sets
    GROUP BY year_id
),
yoy AS (
    SELECT
        year_id,
        sets_released,
        LAG(sets_released) OVER (ORDER BY year_id) AS prev_year_sets,
        total_parts,
        LAG(total_parts)   OVER (ORDER BY year_id) AS prev_year_parts
    FROM yearly_stats
)
SELECT
    year_id,
    sets_released,
    prev_year_sets,
    ROUND(100.0 * (sets_released - prev_year_sets) / NULLIF(prev_year_sets, 0), 2) AS yoy_sets_pct,
    total_parts,
    ROUND(100.0 * (total_parts - prev_year_parts) / NULLIF(prev_year_parts, 0), 2) AS yoy_parts_pct
FROM yoy
WHERE year_id >= 2010
ORDER BY year_id;

-- ----------------------------------------------------------------------------
-- WF-04: LEAD() — Theme Hiatus & Revival Detection (Gaps >= 5 Years)
-- ----------------------------------------------------------------------------
WITH parent_years AS (
    SELECT DISTINCT
        dp.parent_theme_name,
        fs.year_id
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
),
gaps AS (
    SELECT
        parent_theme_name,
        year_id AS active_year,
        LEAD(year_id) OVER (
            PARTITION BY parent_theme_name
            ORDER BY year_id
        ) AS next_active_year
    FROM parent_years
)
SELECT
    parent_theme_name,
    active_year                       AS last_year_before_hiatus,
    next_active_year                  AS revival_year,
    (next_active_year - active_year)  AS gap_years
FROM gaps
WHERE next_active_year - active_year >= 5
ORDER BY gap_years DESC, parent_theme_name
LIMIT 15;

-- ----------------------------------------------------------------------------
-- WF-05: Running Totals — Cumulative Catalog Sets & Parts (1975-2025)
-- ----------------------------------------------------------------------------
WITH yearly AS (
    SELECT
        year_id,
        COUNT(*)       AS sets_count,
        SUM(num_parts) AS parts_count
    FROM fact_sets
    GROUP BY year_id
)
SELECT
    year_id,
    sets_count,
    SUM(sets_count) OVER (
        ORDER BY year_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_sets,
    parts_count,
    SUM(parts_count) OVER (
        ORDER BY year_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_parts,
    ROUND(
        100.0 * SUM(parts_count) OVER (
            ORDER BY year_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / SUM(parts_count) OVER (),
        2
    ) AS pct_of_all_time_parts
FROM yearly
WHERE year_id % 5 = 0 OR year_id = 2025
ORDER BY year_id;

-- ----------------------------------------------------------------------------
-- WF-06: 5-Year Moving Average — Smoothing Set Complexity & Minifig Density
-- ----------------------------------------------------------------------------
WITH yearly_avg AS (
    SELECT
        year_id,
        ROUND(AVG(num_parts), 1)             AS avg_parts_per_set,
        ROUND(100.0 * AVG(has_minifigs), 1)  AS pct_sets_with_minifigs
    FROM fact_sets
    GROUP BY year_id
)
SELECT
    year_id,
    avg_parts_per_set,
    ROUND(
        AVG(avg_parts_per_set) OVER (
            ORDER BY year_id
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ),
        1
    ) AS ma5_avg_parts,
    pct_sets_with_minifigs,
    ROUND(
        AVG(pct_sets_with_minifigs) OVER (
            ORDER BY year_id
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ),
        1
    ) AS ma5_minifig_pct
FROM yearly_avg
WHERE year_id >= 2000
ORDER BY year_id;

-- ----------------------------------------------------------------------------
-- WF-07: Partitioned Running Total — Cumulative Milestone Progress per
--        Top-5 Parent Theme (Every 5 Years from 2000-2025)
-- ----------------------------------------------------------------------------
WITH top5_parents AS (
    SELECT dt.parent_theme_id
    FROM fact_sets fs
    JOIN dim_theme dt ON dt.theme_id = fs.theme_id
    GROUP BY dt.parent_theme_id
    ORDER BY COUNT(*) DESC
    LIMIT 5
),
theme_year AS (
    SELECT
        dp.parent_theme_name,
        fs.year_id,
        COUNT(*) AS yearly_sets
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    WHERE dt.parent_theme_id IN (SELECT parent_theme_id FROM top5_parents)
    GROUP BY dp.parent_theme_name, fs.year_id
),
cum_theme AS (
    SELECT
        parent_theme_name,
        year_id,
        yearly_sets,
        SUM(yearly_sets) OVER (
            PARTITION BY parent_theme_name
            ORDER BY year_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cum_sets,
        SUM(yearly_sets) OVER (PARTITION BY parent_theme_name) AS lifetime_sets
    FROM theme_year
)
SELECT
    parent_theme_name,
    year_id,
    yearly_sets,
    cum_sets,
    ROUND(100.0 * cum_sets / lifetime_sets, 1) AS pct_lifetime_sets
FROM cum_theme
WHERE year_id IN (2000, 2005, 2010, 2015, 2020, 2025)
ORDER BY parent_theme_name, year_id;

-- ----------------------------------------------------------------------------
-- WF-08: FIRST_VALUE() & LAST_VALUE() — Debut vs Latest Year Avg Set Size
--        per Enduring Parent Theme (requires explicit full-partition frame!)
-- ----------------------------------------------------------------------------
WITH theme_yearly_avg AS (
    SELECT
        dp.parent_theme_name,
        fs.year_id,
        COUNT(*)                 AS sets_in_year,
        ROUND(AVG(fs.num_parts), 1) AS avg_parts
    FROM fact_sets fs
    JOIN dim_theme dt        ON dt.theme_id = fs.theme_id
    JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
    GROUP BY dp.parent_theme_name, fs.year_id
),
endpoints AS (
    SELECT DISTINCT
        parent_theme_name,
        FIRST_VALUE(year_id)   OVER w AS debut_year,
        FIRST_VALUE(avg_parts) OVER w AS debut_avg_parts,
        LAST_VALUE(year_id)    OVER w AS latest_year,
        LAST_VALUE(avg_parts)  OVER w AS latest_avg_parts,
        COUNT(*)               OVER (PARTITION BY parent_theme_name) AS active_years
    FROM theme_yearly_avg
    WINDOW w AS (
        PARTITION BY parent_theme_name
        ORDER BY year_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    )
)
SELECT
    parent_theme_name,
    debut_year,
    debut_avg_parts,
    latest_year,
    latest_avg_parts,
    active_years,
    ROUND(latest_avg_parts - debut_avg_parts, 1) AS complexity_shift_parts
FROM endpoints
WHERE active_years >= 20
ORDER BY complexity_shift_parts DESC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- WF-09: NTILE(4) — Part-Count Quartiles by Decade
-- ----------------------------------------------------------------------------
WITH tiled AS (
    SELECT
        dy.decade,
        fs.num_parts,
        NTILE(4) OVER (
            PARTITION BY dy.decade
            ORDER BY fs.num_parts
        ) AS quartile
    FROM fact_sets fs
    JOIN dim_year dy ON dy.year_id = fs.year_id
)
SELECT
    decade,
    MAX(CASE WHEN quartile = 1 THEN num_parts END) AS q1_max_parts,
    MAX(CASE WHEN quartile = 2 THEN num_parts END) AS median_max_parts,
    MAX(CASE WHEN quartile = 3 THEN num_parts END) AS q3_max_parts,
    MAX(num_parts)                                 AS p100_max_parts,
    COUNT(*)                                       AS total_sets
FROM tiled
GROUP BY decade
ORDER BY decade;

-- ----------------------------------------------------------------------------
-- WF-10: PERCENT_RANK() & CUME_DIST() — Top 0.1% Most Widely Reused Minifigures
-- ----------------------------------------------------------------------------
WITH fig_dist AS (
    SELECT
        fig_num,
        fig_name,
        num_parts,
        total_sets_appeared,
        ROUND(PERCENT_RANK() OVER (ORDER BY total_sets_appeared), 4) AS pct_rank,
        ROUND(CUME_DIST()    OVER (ORDER BY total_sets_appeared), 4) AS cume_dist
    FROM fact_minifigures
)
SELECT
    fig_num,
    fig_name,
    num_parts,
    total_sets_appeared,
    pct_rank,
    cume_dist
FROM fig_dist
WHERE pct_rank >= 0.999
ORDER BY total_sets_appeared DESC, fig_num;
