-- ============================================================================
-- Phase 1 — Script 01: DDL, DML, Normalization (1NF-3NF), Star Schema,
--                     Constraints, ACID Transactions & Indexing/Performance
-- Target Engine: SQLite 3.35+ (tested on SQLite 3.50.4; standard SQL notes
--                included for PostgreSQL equivalents)
-- Dataset: LEGO Catalog (1975-2025)
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. DATA MODELING: NORMALIZATION (1NF -> 2NF -> 3NF) & STAR SCHEMA DESIGN
-- ----------------------------------------------------------------------------
-- Why normalize the raw CSVs?
--   * 1NF: Raw CSVs have atomic values, but `raw_lego_themes` contains 2
--     duplicate `(theme_name, parent_theme)` pairs:
--       - ('Technic', 'Educational and Dacta'): id 525 (280 sets) & id 529 (48 sets)
--       - ('Creator', 'Seasonal'):              id 228 (34 sets)  & id 214 (4 sets)
--     Joining `raw_lego_sets` on `theme_name` alone creates a many-to-many blowup
--     (46 theme names appear under multiple parent themes!).
--   * 2NF / 3NF: `raw_lego_sets` stores `theme_name` and `parent_theme` on every
--     set row (transitive dependency: set_num -> theme_id -> parent_theme),
--     plus derived column `has_minifigs` (determined by `num_minifigs > 0`).
--     `raw_lego_themes` also stores derived aggregate `total_sets`.
--
-- Dimensional / Star Schema (EDW Warehousing Lens):
--   Dimensions:
--     - dim_parent_theme (parent_theme_id PK, parent_theme_name UNIQUE)
--     - dim_theme        (theme_id PK, theme_name, parent_theme_id FK, ...)
--     - dim_year         (year_id PK, decade, era_label)
--   Facts:
--     - fact_sets        (set_num PK, year_id FK, theme_id FK, measures...)
--     - fact_minifigures (fig_num PK, fig_name, num_parts, total_sets_appeared)
-- ----------------------------------------------------------------------------

DROP TABLE IF EXISTS etl_audit_log;
DROP TABLE IF EXISTS fact_sets;
DROP TABLE IF EXISTS fact_minifigures;
DROP TABLE IF EXISTS dim_theme;
DROP TABLE IF EXISTS dim_parent_theme;
DROP TABLE IF EXISTS dim_year;

-- Dimension 1: Parent Themes (3NF lookup — eliminates repeated parent_theme text)
CREATE TABLE dim_parent_theme (
    parent_theme_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_theme_name TEXT NOT NULL UNIQUE
);

-- Dimension 2: Themes (conformed on unique (theme_name, parent_theme_id))
CREATE TABLE dim_theme (
    theme_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    theme_name        TEXT NOT NULL,
    parent_theme_id   INTEGER NOT NULL,
    source_theme_ids  TEXT NOT NULL,
    reported_sets     INTEGER NOT NULL CHECK (reported_sets >= 0),
    FOREIGN KEY (parent_theme_id) REFERENCES dim_parent_theme(parent_theme_id),
    UNIQUE (theme_name, parent_theme_id)
);

-- Dimension 3: Calendar Year Spine (1975-2025)
CREATE TABLE dim_year (
    year_id    INTEGER PRIMARY KEY CHECK (year_id BETWEEN 1975 AND 2025),
    decade     INTEGER NOT NULL,
    era_label  TEXT NOT NULL
);

-- Fact Table 1: LEGO Sets
CREATE TABLE fact_sets (
    set_num           TEXT PRIMARY KEY,
    set_name          TEXT NOT NULL,
    year_id           INTEGER NOT NULL,
    theme_id          INTEGER NOT NULL,
    num_parts         INTEGER NOT NULL CHECK (num_parts > 0),
    num_minifigs      INTEGER NOT NULL CHECK (num_minifigs >= 0),
    num_unique_colors INTEGER NOT NULL CHECK (num_unique_colors >= 0),
    has_minifigs      INTEGER NOT NULL CHECK (has_minifigs IN (0, 1)),
    img_url           TEXT NOT NULL,
    FOREIGN KEY (year_id)  REFERENCES dim_year(year_id),
    FOREIGN KEY (theme_id) REFERENCES dim_theme(theme_id)
);

-- Fact Table 2: LEGO Minifigures
CREATE TABLE fact_minifigures (
    fig_num             TEXT PRIMARY KEY,
    fig_name            TEXT NOT NULL,
    num_parts           INTEGER NOT NULL CHECK (num_parts > 0),
    total_sets_appeared INTEGER NOT NULL CHECK (total_sets_appeared >= 1),
    img_url             TEXT NOT NULL
);

-- ----------------------------------------------------------------------------
-- 2. DDL EVOLUTION: ALTER TABLE
-- ----------------------------------------------------------------------------
-- Add a computed-at-ETL complexity tier column to fact_sets after creation.
ALTER TABLE fact_sets
    ADD COLUMN size_tier TEXT DEFAULT 'Unclassified'
    CHECK (size_tier IN ('Micro (<50)', 'Small (50-249)', 'Medium (250-999)', 'Large (1000+)', 'Unclassified'));

-- ----------------------------------------------------------------------------
-- 3. DML & TRANSACTIONS (ACID: Atomicity, Consistency, Isolation, Durability)
-- ----------------------------------------------------------------------------
CREATE TABLE etl_audit_log (
    log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    step_name   TEXT NOT NULL,
    row_count   INTEGER NOT NULL CHECK (row_count >= 0),
    status      TEXT NOT NULL CHECK (status IN ('STARTED', 'COMMITTED', 'ROLLED_BACK')),
    logged_at   TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Demonstrate SAVEPOINT & ROLLBACK inside an explicit transaction:
BEGIN TRANSACTION;

INSERT INTO etl_audit_log (step_name, row_count, status)
VALUES ('load_dimensions_and_facts', 0, 'STARTED');

SAVEPOINT before_bad_insert;

-- Simulate a transient staging mistake that we roll back cleanly:
INSERT INTO etl_audit_log (step_name, row_count, status)
VALUES ('erroneous_duplicate_step', 999999, 'STARTED');

ROLLBACK TO SAVEPOINT before_bad_insert;
RELEASE SAVEPOINT before_bad_insert;

-- Populate dim_parent_theme
INSERT INTO dim_parent_theme (parent_theme_name)
SELECT DISTINCT parent_theme
FROM raw_lego_themes
ORDER BY parent_theme;

-- Populate dim_theme (collapsing the 2 duplicate (theme_name, parent_theme) rows)
INSERT INTO dim_theme (theme_name, parent_theme_id, source_theme_ids, reported_sets)
SELECT
    t.theme_name,
    p.parent_theme_id,
    GROUP_CONCAT(t.id, ',') AS source_theme_ids,
    SUM(t.total_sets)       AS reported_sets
FROM raw_lego_themes t
JOIN dim_parent_theme p
  ON p.parent_theme_name = t.parent_theme
GROUP BY t.theme_name, p.parent_theme_id
ORDER BY p.parent_theme_id, t.theme_name;

-- Populate dim_year (1975-2025) using a Recursive CTE
WITH RECURSIVE years(y) AS (
    SELECT 1975
    UNION ALL
    SELECT y + 1 FROM years WHERE y < 2025
)
INSERT INTO dim_year (year_id, decade, era_label)
SELECT
    y,
    (y / 10) * 10 AS decade,
    CASE
        WHEN y < 1990 THEN '1975-1989 Classic Era'
        WHEN y < 2005 THEN '1990-2004 Expansion Era'
        WHEN y < 2015 THEN '2005-2014 Modern Era'
        ELSE '2015-2025 Contemporary Era'
    END AS era_label
FROM years;

-- Populate fact_sets with normalized FKs and derived size_tier
INSERT INTO fact_sets (
    set_num, set_name, year_id, theme_id,
    num_parts, num_minifigs, num_unique_colors, has_minifigs, img_url, size_tier
)
SELECT
    s.set_num,
    s.name,
    s.year,
    dt.theme_id,
    s.num_parts,
    s.num_minifigs,
    s.num_unique_colors,
    CASE WHEN s.has_minifigs = 'True' THEN 1 ELSE 0 END,
    s.img_url,
    CASE
        WHEN s.num_parts < 50   THEN 'Micro (<50)'
        WHEN s.num_parts < 250  THEN 'Small (50-249)'
        WHEN s.num_parts < 1000 THEN 'Medium (250-999)'
        ELSE 'Large (1000+)'
    END
FROM raw_lego_sets s
JOIN dim_parent_theme dp
  ON dp.parent_theme_name = s.parent_theme
JOIN dim_theme dt
  ON dt.theme_name = s.theme_name
 AND dt.parent_theme_id = dp.parent_theme_id;

-- Populate fact_minifigures
INSERT INTO fact_minifigures (fig_num, fig_name, num_parts, total_sets_appeared, img_url)
SELECT fig_num, name, num_parts, total_sets_appeared, img_url
FROM raw_lego_minifigures;

INSERT INTO etl_audit_log (step_name, row_count, status)
SELECT 'load_fact_sets_complete', COUNT(*), 'COMMITTED' FROM fact_sets;

COMMIT;

-- ----------------------------------------------------------------------------
-- 4. PERFORMANCE: INDEXING & QUERY EXECUTION PLANS (EXPLAIN QUERY PLAN)
-- ----------------------------------------------------------------------------
-- Create B-Tree indexes on foreign keys and common analytical filter/sort columns
CREATE INDEX idx_fact_sets_year        ON fact_sets(year_id);
CREATE INDEX idx_fact_sets_theme       ON fact_sets(theme_id);
CREATE INDEX idx_fact_sets_year_parts  ON fact_sets(year_id, num_parts DESC);
CREATE INDEX idx_dim_theme_parent      ON dim_theme(parent_theme_id);
CREATE INDEX idx_fact_minifigs_sets    ON fact_minifigures(total_sets_appeared DESC);

-- Inspect execution plan using the composite index idx_fact_sets_year_parts
EXPLAIN QUERY PLAN
SELECT set_num, set_name, num_parts
FROM fact_sets
WHERE year_id = 2024
  AND num_parts >= 2000
ORDER BY num_parts DESC;

-- ----------------------------------------------------------------------------
-- 5. POSTGRESQL PARTITIONING CONCEPT (Reference DDL — not executed in SQLite)
-- ----------------------------------------------------------------------------
-- On large-scale warehouse tables (10M+ rows), range partitioning by year/decade
-- prunes partitions at query time:
--
--   CREATE TABLE fact_sets_part (
--       set_num TEXT NOT NULL,
--       year_id INT  NOT NULL,
--       ...
--   ) PARTITION BY RANGE (year_id);
--
--   CREATE TABLE fact_sets_1975_1989 PARTITION OF fact_sets_part
--       FOR VALUES FROM (1975) TO (1990);
--   CREATE TABLE fact_sets_1990_2004 PARTITION OF fact_sets_part
--       FOR VALUES FROM (1990) TO (2005);
--   ...
-- ----------------------------------------------------------------------------

-- Verification summary: row counts & referential check
SELECT 'dim_parent_theme' AS table_name, COUNT(*) AS row_count FROM dim_parent_theme
UNION ALL
SELECT 'dim_theme',        COUNT(*) FROM dim_theme
UNION ALL
SELECT 'dim_year',         COUNT(*) FROM dim_year
UNION ALL
SELECT 'fact_sets',        COUNT(*) FROM fact_sets
UNION ALL
SELECT 'fact_minifigures', COUNT(*) FROM fact_minifigures
UNION ALL
SELECT 'etl_audit_log',    COUNT(*) FROM etl_audit_log;
