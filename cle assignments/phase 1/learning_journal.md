# Phase 1 Learning Journal — SQL & Data Modeling

## Entry 1: Profiling & Normalization Trap (`lego_themes` vs `lego_sets`)
- **What broke / surprised me**: `raw_lego_themes` has `464` rows, but only `400` distinct `theme_name` values and `462` distinct `(theme_name, parent_theme)` pairs. Joining `raw_lego_sets` on `theme_name` alone inflates row counts because `46` theme names (like `Star Wars`, `Technic`, `Town`) appear under multiple parent themes.
- **What I fixed**: Built a `3NF` / Star Schema dimension `dim_theme` grouped by `(theme_name, parent_theme_id)` that merges the `2` duplicate pairs (`('Technic', 'Educational and Dacta')` and `('Creator', 'Seasonal')`), preserving `source_theme_ids` and summing `reported_sets`. Verified `0` count mismatches across all `462` themes against `fact_sets`.
- **Takeaway**: Always check natural-key uniqueness before writing a join, and verify post-join row counts against the fact table.

## Entry 2: Window Frame Pitfall in `LAST_VALUE()`
- **What broke / surprised me**: Using `LAST_VALUE(col) OVER (PARTITION BY ... ORDER BY year_id)` without an explicit frame returns the *current row's* value instead of the partition's final value, because the default window frame with `ORDER BY` is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.
- **What I fixed**: Added a named `WINDOW w AS (PARTITION BY ... ORDER BY year_id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)` in `WF-08` (`sql/03_window_functions_10_queries.sql`).
- **Takeaway**: Always specify `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` when using `LAST_VALUE()` or `NTH_VALUE()`.

## Entry 3: Cohort Retention Edge Case (Future Windows)
- **What broke / surprised me**: In the debut-decade cohort retention query (`Q4` in `sql/04_mini_project_analytics_report.sql`), `2000s + 30y` (`2030`) and `2010s + 20y` (`2030`) initially showed `0.0%` retention, making active cohorts look churned when the future decade simply has not occurred yet.
- **What I fixed**: Guarded each horizon with `CASE WHEN c.debut_decade + <offset> <= 2020 THEN ... END` so unreached horizons return `NULL` instead of misleading `0.0%`.
- **Takeaway**: Distinguish true `0%` churn from right-censored / unelapsed cohort windows.
