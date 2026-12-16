# Phase 1 (Week 1–2): SQL — Foundation to Advanced

This folder contains the complete **Phase 1 SQL Assignment** built on the **LEGO Catalog Dataset (1975–2025)**, following the Data Engineering Roadmap (Core Topics, Hands-On Activities, Learning Journal, and the 10-Question SQL Mini-Project).

---

## Folder Structure

```text
phase 1/
├── README.md                                  # Assignment overview, schema & how to run
├── learning_journal.md                        # Phase 1 engineering notes & pitfalls fixed
├── lego_1975_2025.db                          # Pre-built SQLite 3.50.4 database (raw + star schema)
├── setup_sqlite_db.py                         # Loads raw CSVs into SQLite staging tables
├── run_and_verify_sql.py                      # Executes all SQL scripts & generates report_results.md
├── data/
│   ├── lego_sets_1975_2025.csv                # 18,540 sets (1975–2025)
│   ├── lego_themes_1975_2025.csv              # 464 theme records
│   └── lego_minifigures_1975_2025.csv         # 15,790 minifigures
├── sql/
│   ├── 01_ddl_and_data_modeling.sql           # 1NF–3NF, Star Schema, DDL/DML, ACID, Indexes, EXPLAIN
│   ├── 02_core_topics_practice.sql            # Basics, 6 Join types, Subqueries/CTEs, Set ops
│   ├── 03_window_functions_10_queries.sql     # Hands-On #4: 10 window-function queries
│   └── 04_mini_project_analytics_report.sql   # Mini-Project: 10 business questions (pure SQL)
└── output/
    └── report_results.md                      # Executed query output tables from all scripts
```

---

## Dataset Profile & Data Modeling Insights

1. **`raw_lego_sets`** (`18,540` rows, `1975–2025`): `set_num` PK, `year`, denormalized `(theme_name, parent_theme)`, `num_parts` (1–11,695), `num_minifigs` (0–100), `num_unique_colors` (0–57), `has_minifigs`.
2. **`raw_lego_themes`** (`464` rows): `id` PK, `400` distinct `theme_name`s, `144` distinct `parent_theme`s.
   - **Key Discovery**: `46` `theme_name` values appear under multiple parent themes (e.g., `Star Wars`, `Technic`, `Town`), and `2` `(theme_name, parent_theme)` pairs appear twice in `raw_lego_themes`:
     - `('Technic', 'Educational and Dacta')`: `id 525` (`280` sets) + `id 529` (`48` sets) = `328` sets
     - `('Creator', 'Seasonal')`: `id 228` (`34` sets) + `id 214` (`4` sets) = `38` sets
   - Joining `raw_lego_sets` on `theme_name` alone causes a many-to-many blowup; joining on `(theme_name, parent_theme)` after collapsing those 2 duplicates yields `462` clean conformed rows in `dim_theme` with **0** count mismatches against `fact_sets`.
3. **`raw_lego_minifigures`** (`15,790` rows): `fig_num` PK, `num_parts` (2–143), `total_sets_appeared` (1–41).

### Star Schema (`01_ddl_and_data_modeling.sql`)
- **`dim_parent_theme`** (`144` rows)
- **`dim_theme`** (`462` rows, FK -> `dim_parent_theme`)
- **`dim_year`** (`51` rows, 1975–2025 generated via `WITH RECURSIVE`)
- **`fact_sets`** (`18,540` rows, FKs -> `dim_year`, `dim_theme`, `CHECK` constraints, `ALTER TABLE` `size_tier`, B-tree indexes)
- **`fact_minifigures`** (`15,790` rows, `CHECK` constraints, indexed on `total_sets_appeared`)

---

## Roadmap Coverage Checklist

- [x] **Core Topics**: `SELECT/WHERE/GROUP BY/HAVING/DISTINCT`, `INNER/LEFT/RIGHT/FULL OUTER/SELF/CROSS JOIN`, correlated & non-correlated subqueries, `WITH` & `RECURSIVE` CTEs, 10 window functions, `UNION/UNION ALL/INTERSECT/EXCEPT`, `1NF–3NF` & Star Schema, `CREATE/ALTER/CHECK/FK/UNIQUE` + `BEGIN/SAVEPOINT/ROLLBACK/COMMIT`, B-tree indexes & `EXPLAIN QUERY PLAN` + PostgreSQL range-partitioning reference DDL.
- [x] **Hands-On #1 & #2**: Local SQLite 3.50.4 database (`lego_1975_2025.db`) created and loaded from the 3 CSV files.
- [x] **Hands-On #4**: 10 window-function queries written from scratch in [`sql/03_window_functions_10_queries.sql`](sql/03_window_functions_10_queries.sql).
- [x] **Mini-Project**: 10-question **"LEGO Catalog & Product Analytics"** report written in pure SQL in [`sql/04_mini_project_analytics_report.sql`](sql/04_mini_project_analytics_report.sql), with verified results in [`output/report_results.md`](output/report_results.md).
- [ ] **Hands-On #3 (Self-Paced)**: Solve 40–50 SQL problems on LeetCode (Database) / HackerRank SQL focusing on joins and window functions.

---

## How to Re-Run Locally

```powershell
cd "c:\Users\radha\Downloads\cle assignments\phase 1"
python run_and_verify_sql.py
```

This rebuilds `lego_1975_2025.db` from `data/*.csv`, executes all 4 SQL scripts (`68` SQL statements), verifies zero errors, and regenerates `output/report_results.md`.
