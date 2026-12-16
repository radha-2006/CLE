# Phase 2 — SQL vs Pandas Parity Report (5 Queries)

All 5 Phase 1 SQL queries were rebuilt using `pandas` (`merge`, `groupby`, `agg`, `pivot_table`, `shift`, `rolling`, `cut`) and compared against SQLite outputs queried via `sqlalchemy`.

## Parity Summary

| Query | Shape (rows x cols) | Max Numeric Diff (rounding) | Status |
| --- | --- | --- | --- |
| Q1: Top 10 Parent Themes | 10 x 10 | 0.0 | PASS |
| Q2: 50-Year Era Complexity Shift | 4 x 7 | 0.0 | PASS |
| Q3: YoY Growth (2010-2025) | 16 x 6 | 0.0 | PASS |
| Q4: 5-Year Moving Average (2000-2025) | 26 x 5 | 0.1 | PASS |
| Q5: Minifigure Reuse Tiers | 4 x 6 | 0.0 | PASS |

## Q1 (Pandas): Top 10 Parent Themes

| rank_by_sets | parent_theme_name | subtheme_count | total_sets | share_of_sets_pct | total_parts | share_of_parts_pct | avg_parts_per_set | total_minifigs | pct_sets_with_minifigs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Duplo | 38 | 1368 | 7.38 | 49819 | 1.18 | 36.4 | 3 | 0.1 |
| 2 | Educational and Dacta | 18 | 959 | 5.17 | 172523 | 4.07 | 179.9 | 672 | 7.3 |
| 3 | Star Wars | 2 | 958 | 5.17 | 398280 | 9.41 | 415.7 | 2338 | 69.4 |
| 4 | City | 18 | 845 | 4.56 | 213054 | 5.03 | 252.1 | 2203 | 95.3 |
| 5 | Collectible Minifigures | 50 | 789 | 4.26 | 6772 | 0.16 | 8.6 | 885 | 98.5 |
| 6 | Town | 15 | 643 | 3.47 | 84736 | 2.0 | 131.8 | 1284 | 91.9 |
| 7 | Ninjago | 2 | 622 | 3.35 | 171535 | 4.05 | 275.8 | 1554 | 92.3 |
| 8 | Friends | 1 | 616 | 3.32 | 152660 | 3.61 | 247.8 | 941 | 70.8 |
| 9 | Gear | 12 | 586 | 3.16 | 10373 | 0.24 | 17.7 | 307 | 31.1 |
| 10 | Creator | 7 | 576 | 3.11 | 224775 | 5.31 | 390.2 | 237 | 14.8 |

## Q2 Pivot Table (Pandas): Era x Size Tier Set Counts

| era_label | Micro (<50) | Small (50-249) | Medium (250-999) | Large (1000+) | Total |
| --- | --- | --- | --- | --- | --- |
| 1975-1989 Classic Era | 929 | 493 | 190 | 1 | 1613 |
| 1990-2004 Expansion Era | 2295 | 1318 | 506 | 63 | 4182 |
| 2005-2014 Modern Era | 2026 | 1373 | 843 | 174 | 4416 |
| 2015-2025 Contemporary Era | 3311 | 2478 | 1915 | 625 | 8329 |
| Total | 8561 | 5662 | 3454 | 863 | 18540 |

## Q5 (Pandas): Minifigure Reuse Tiers

| reuse_tier | minifigure_count | pct_of_minifigs | total_appearances | pct_of_appearances | avg_parts_per_fig |
| --- | --- | --- | --- | --- | --- |
| 1. Exclusive (1 set) | 12725 | 80.59 | 12725 | 57.53 | 4.96 |
| 2. Limited Reuse (2-4 sets) | 2692 | 17.05 | 6544 | 29.58 | 4.68 |
| 3. Recurring (5-9 sets) | 310 | 1.96 | 1847 | 8.35 | 4.45 |
| 4. Evergreen Staple (10+ sets) | 63 | 0.4 | 1004 | 4.54 | 4.24 |
