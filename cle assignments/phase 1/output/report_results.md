# Phase 1 — Executed SQL Verification & Analytics Report

Database: `lego_1975_2025.db` (SQLite 3.50.4)

## Script: `01_ddl_and_data_modeling.sql`

### Add a computed-at-ETL complexity tier column to fact_sets after creation.

_0 rows returned._

### Inspect execution plan using the composite index idx_fact_sets_year_parts

| id | parent | notused | detail |
| --- | --- | --- | --- |
| 4 | 0 | 50 | SEARCH fact_sets USING INDEX idx_fact_sets_year_parts (year_id=? AND num_parts>?) |

### Verification summary: row counts & referential check

| table_name | row_count |
| --- | --- |
| dim_parent_theme | 144 |
| dim_theme | 462 |
| dim_year | 51 |
| fact_sets | 18540 |
| fact_minifigures | 15790 |
| etl_audit_log | 2 |

## Script: `02_core_topics_practice.sql`

### Q1.1: Distinct decades & eras present in the catalog

| decade | era_label |
| --- | --- |
| 1970 | 1975-1989 Classic Era |
| 1980 | 1975-1989 Classic Era |
| 1990 | 1990-2004 Expansion Era |
| 2000 | 1990-2004 Expansion Era |
| 2000 | 2005-2014 Modern Era |
| 2010 | 2005-2014 Modern Era |
| 2010 | 2015-2025 Contemporary Era |
| 2020 | 2015-2025 Contemporary Era |

### Q1.2: Parent themes with >= 200 sets and avg >= 300 parts since 2010

| parent_theme_name | total_sets | avg_parts | max_parts | total_minifigs |
| --- | --- | --- | --- | --- |
| Technic | 239 | 859.6 | 4108 | 0 |
| Star Wars | 747 | 411.4 | 9031 | 1747 |
| Creator | 341 | 406.1 | 5923 | 212 |
| Disney | 254 | 357.5 | 4837 | 576 |
| Super Heroes Marvel | 348 | 334.2 | 5202 | 914 |
| Super Heroes DC | 228 | 323.4 | 4210 | 506 |

### Q2.1: INNER JOIN — Top 10 largest sets with full theme hierarchy & era

| set_num | set_name | year_id | era_label | parent_theme_name | theme_name | num_parts |
| --- | --- | --- | --- | --- | --- | --- |
| 31203-1 | World Map | 2021 | 2015-2025 Contemporary Era | LEGO Art | LEGO Art | 11695 |
| BIGBOX-1 | The Ultimate Battle for Chima | 2015 | 2015-2025 Contemporary Era | Legends of Chima | Legends of Chima | 10001 |
| 10307-1 | Eiffel Tower | 2022 | 2015-2025 Contemporary Era | Icons | Icons | 10001 |
| 10294-1 | Titanic | 2021 | 2015-2025 Contemporary Era | Icons | Icons | 9092 |
| 10276-1 | Colosseum | 2020 | 2015-2025 Contemporary Era | Icons | Icons | 9036 |
| 75419-1 | Death Star | 2025 | 2015-2025 Contemporary Era | Star Wars | Ultimate Collector Series | 9031 |
| 75192-1 | Millennium Falcon | 2017 | 2015-2025 Contemporary Era | Star Wars | Ultimate Collector Series | 7541 |
| 75313-1 | AT-AT | 2021 | 2015-2025 Contemporary Era | Star Wars | Ultimate Collector Series | 6785 |
| 75331-1 | The Razor Crest | 2022 | 2015-2025 Contemporary Era | Star Wars | Ultimate Collector Series | 6187 |
| 10316-1 | Lord of the Rings: Rivendell | 2023 | 2015-2025 Contemporary Era | Icons | Icons | 6181 |

### Q2.2: LEFT JOIN — Preserve all years 1995-2025 for 'Harry Potter' sets,

| year_id | harry_potter_sets | total_parts |
| --- | --- | --- |
| 2000 | 0 | 0 |
| 2001 | 11 | 2326 |
| 2002 | 16 | 2423 |
| 2003 | 2 | 332 |
| 2004 | 11 | 3591 |
| 2005 | 5 | 2115 |
| 2006 | 0 | 0 |
| 2007 | 1 | 946 |
| 2008 | 0 | 0 |
| 2009 | 0 | 0 |
| 2010 | 6 | 3180 |
| 2011 | 7 | 2960 |
| 2012 | 0 | 0 |
| 2013 | 0 | 0 |
| 2014 | 0 | 0 |
| 2015 | 0 | 0 |
| 2016 | 0 | 0 |
| 2017 | 0 | 0 |
| 2018 | 19 | 15234 |
| 2019 | 8 | 2863 |
| 2020 | 10 | 9852 |
| 2021 | 16 | 10251 |
| 2022 | 14 | 11730 |
| 2023 | 17 | 14408 |
| 2024 | 20 | 11317 |
| 2025 | 19 | 16150 |

### Q2.3: RIGHT JOIN — Equivalent pattern reversing table order (SQLite 3.39+ / PostgreSQL)

| year_id | large_sets_count |
| --- | --- |
| 1975 | 0 |
| 1985 | 1 |
| 1995 | 2 |
| 2005 | 16 |
| 2015 | 25 |
| 2025 | 97 |

### Q2.4: FULL OUTER JOIN — Compare parent themes active in the 1980s vs 2020s

| parent_theme | sets_1980s | sets_2020s | lifecycle_status |
| --- | --- | --- | --- |
| City | 0 | 343 | 2020s Only (Modern) |
| Books | 7 | 280 | Active Both Eras |
| Ninjago | 0 | 279 | 2020s Only (Modern) |
| Friends | 0 | 278 | 2020s Only (Modern) |
| Duplo | 136 | 140 | Active Both Eras |
| Star Wars | 0 | 270 | 2020s Only (Modern) |
| Service Packs | 259 | 0 | 1980s Only (Retired/Renamed) |
| Collectible Minifigures | 0 | 235 | 2020s Only (Modern) |
| Seasonal | 7 | 210 | Active Both Eras |
| Super Heroes Marvel | 0 | 216 | 2020s Only (Modern) |
| Promotional | 25 | 182 | Active Both Eras |
| LEGO Brand Store | 0 | 197 | 2020s Only (Modern) |
| Town | 179 | 0 | 1980s Only (Retired/Renamed) |
| Educational and Dacta | 118 | 59 | Active Both Eras |
| Technic | 45 | 119 | Active Both Eras |
| Super Mario | 0 | 154 | 2020s Only (Modern) |
| Creator | 0 | 149 | 2020s Only (Modern) |
| Disney | 0 | 148 | 2020s Only (Modern) |
| Universal Building Set | 141 | 0 | 1980s Only (Retired/Renamed) |
| Other | 0 | 134 | 2020s Only (Modern) |

### Q2.5: SELF JOIN — Detect ambiguous theme names that exist under DIFFERENT

| theme_name | parent_theme_a | sets_a | parent_theme_b | sets_b |
| --- | --- | --- | --- | --- |
| Star Wars | Seasonal | 15 | Star Wars | 909 |
| Star Wars | Star Wars | 909 | Technic | 10 |
| Star Wars | Mindstorms | 2 | Star Wars | 909 |
| Technic | Educational and Dacta | 328 | Technic | 412 |
| Friends | Friends | 616 | Seasonal | 14 |
| Friends | Friends | 616 | Juniors | 8 |
| Ninjago | Juniors | 4 | Ninjago | 590 |
| Technic | Service Packs | 151 | Technic | 412 |
| Technic | Educational and Dacta | 328 | Service Packs | 151 |
| Technic | Books | 8 | Technic | 412 |
| Town | Duplo | 347 | Town | 31 |
| Town | Duplo | 347 | Educational and Dacta | 30 |
| Service Packs | Educational and Dacta | 88 | Service Packs | 275 |
| Technic | Books | 8 | Educational and Dacta | 328 |
| Promotional | Promotional | 239 | Racers | 21 |

### Q2.6: CROSS JOIN — Build a complete Decade x Size Tier matrix so missing

| decade | size_tier | set_count |
| --- | --- | --- |
| 1970 | Large (1000+) | 0 |
| 1970 | Medium (250-999) | 58 |
| 1970 | Micro (<50) | 191 |
| 1970 | Small (50-249) | 150 |
| 1980 | Large (1000+) | 1 |
| 1980 | Medium (250-999) | 132 |
| 1980 | Micro (<50) | 738 |
| 1980 | Small (50-249) | 343 |
| 1990 | Large (1000+) | 21 |
| 1990 | Medium (250-999) | 293 |
| 1990 | Micro (<50) | 1143 |
| 1990 | Small (50-249) | 647 |
| 2000 | Large (1000+) | 119 |
| 2000 | Medium (250-999) | 568 |
| 2000 | Micro (<50) | 1865 |
| 2000 | Small (50-249) | 1216 |
| 2010 | Large (1000+) | 268 |
| 2010 | Medium (250-999) | 1184 |
| 2010 | Micro (<50) | 2799 |
| 2010 | Small (50-249) | 2009 |
| 2020 | Large (1000+) | 454 |
| 2020 | Medium (250-999) | 1219 |
| 2020 | Micro (<50) | 1825 |
| 2020 | Small (50-249) | 1297 |

### Q3.1: Non-correlated subquery — Sets with > 5x the global average part count

| set_num | set_name | year_id | num_parts | global_avg_parts |
| --- | --- | --- | --- | --- |
| 31203-1 | World Map | 2021 | 11695 | 228.4 |
| 10307-1 | Eiffel Tower | 2022 | 10001 | 228.4 |
| BIGBOX-1 | The Ultimate Battle for Chima | 2015 | 10001 | 228.4 |
| 10294-1 | Titanic | 2021 | 9092 | 228.4 |
| 10276-1 | Colosseum | 2020 | 9036 | 228.4 |
| 75419-1 | Death Star | 2025 | 9031 | 228.4 |
| 75192-1 | Millennium Falcon | 2017 | 7541 | 228.4 |
| 75313-1 | AT-AT | 2021 | 6785 | 228.4 |
| 75331-1 | The Razor Crest | 2022 | 6187 | 228.4 |
| 10316-1 | Lord of the Rings: Rivendell | 2023 | 6181 | 228.4 |

### Q3.2: Correlated subquery — Sets whose part count is at least 3x the average

| set_num | set_name | parent_theme_name | year_id | num_parts |
| --- | --- | --- | --- | --- |
| 31203-1 | World Map | LEGO Art | 2021 | 11695 |
| 10307-1 | Eiffel Tower | Icons | 2022 | 10001 |
| BIGBOX-1 | The Ultimate Battle for Chima | Legends of Chima | 2015 | 10001 |
| 10294-1 | Titanic | Icons | 2021 | 9092 |
| 10276-1 | Colosseum | Icons | 2020 | 9036 |
| 75419-1 | Death Star | Star Wars | 2025 | 9031 |
| 75192-1 | Millennium Falcon | Star Wars | 2017 | 7541 |
| 75313-1 | AT-AT | Star Wars | 2021 | 6785 |
| 75331-1 | The Razor Crest | Star Wars | 2022 | 6187 |
| 71799-1 | NINJAGO City Markets | Ninjago | 2023 | 6163 |
| 71043-1 | Hogwarts Castle | Harry Potter | 2018 | 6020 |
| 10256-1 | Taj Mahal | Creator | 2017 | 5923 |

### Q3.3: Recursive CTE — Generate 5-year cohort buckets (1975-2025) and

| period | total_sets | avg_parts | avg_minifigs | largest_set_parts |
| --- | --- | --- | --- | --- |
| 1975-1979 | 399 | 113.2 | 0.8 | 982 |
| 1980-1984 | 442 | 89.9 | 0.92 | 899 |
| 1985-1989 | 772 | 93.8 | 0.77 | 1534 |
| 1990-1994 | 695 | 127.4 | 1.0 | 2195 |
| 1995-1999 | 1409 | 124.8 | 0.87 | 2542 |
| 2000-2004 | 2078 | 130.6 | 0.71 | 5255 |
| 2005-2009 | 1690 | 232.5 | 1.19 | 5922 |
| 2010-2014 | 2726 | 189.4 | 1.38 | 5200 |
| 2015-2019 | 3534 | 241.4 | 1.48 | 10001 |
| 2020-2024 | 3874 | 362.7 | 1.58 | 11695 |
| 2025-2025 | 921 | 405.5 | 1.69 | 9031 |

### Q4.1: UNION vs UNION ALL — Compare distinct vs total parent themes in 1975 vs 2025

| metric | cnt |
| --- | --- |
| UNION (distinct parent themes across 1975 & 2025) | 57 |
| UNION ALL (sum of active parent themes in 1975 + 2025) | 961 |

### Q4.2: INTERSECT — Enduring parent themes active in BOTH 1975-1979 AND 2020-2025

| enduring_parent_theme |
| --- |
| Castle |
| Duplo |
| Educational and Dacta |
| Promotional |
| Seasonal |
| Technic |

### Q4.3: EXCEPT — Classic parent themes active in 1975-1985 that did NOT

| retired_classic_parent_theme |
| --- |
| Boat |
| Building Set with People |
| Fabuland |
| Hobby Sets |
| Homemaker |
| Legoland |
| Minitalia |
| Scala |
| Service Packs |
| Town |
| Train |
| Universal Building Set |

## Script: `03_window_functions_10_queries.sql`

### WF-01: ROW_NUMBER() — "3rd Largest Set per Parent Theme"

| parent_theme_name | set_num | set_name | year_id | third_largest_parts |
| --- | --- | --- | --- | --- |
| Icons | 10276-1 | Colosseum | 2020 | 9036 |
| Star Wars | 75313-1 | AT-AT | 2021 | 6785 |
| Educational and Dacta | 2000409-1 | Window Exploration Bag | 2010 | 5200 |
| Harry Potter | 76405-1 | Hogwarts Express - Collectors' Edition | 2022 | 5139 |
| Ninjago | 70620-1 | NINJAGO City | 2017 | 4873 |
| Creator | 10214-1 | Tower Bridge | 2010 | 4295 |
| LEGO Art | 31205-1 | Jim Lee Batman Collection | 2022 | 4167 |
| BrickLink Designer Program | 910053-1 | The Thieves of Tortuga | 2025 | 4002 |
| Technic | 42055-1 | Bucket Wheel Excavator | 2016 | 3929 |
| Super Heroes Marvel | 76178-1 | Daily Bugle | 2021 | 3803 |
| LEGO Ideas and CUUSOO | 21353-1 | The Botanical Garden | 2024 | 3792 |
| Super Heroes DC | 70922-1 | The Joker Manor | 2017 | 3445 |
| Modular Buildings | 10350-1 | Tudor Corner | 2025 | 3266 |
| Disney | 71044-1 | Disney Train and Station | 2019 | 2927 |
| Sculptures | k34432-1 | Lego Mosaic Dino | 2003 | 2847 |

### WF-02: RANK() vs DENSE_RANK() — Top Minifigures by Set Appearances

| complexity_bucket | rnk | dense_rnk | fig_num | fig_name | num_parts | total_sets_appeared |
| --- | --- | --- | --- | --- | --- | --- |
| Detailed (9+ parts) | 1 | 1 | fig-001332 | Ewar with Pearl Gold Shoulder Armor | 10 | 5 |
| Detailed (9+ parts) | 1 | 1 | fig-010442 | Mouse Droid (MSE-6-series Repair Droid) - Dark Bluish Gray, Solid Stud | 9 | 5 |
| Detailed (9+ parts) | 3 | 2 | fig-000210 | Razcal with Shoulder Armor | 10 | 4 |
| Detailed (9+ parts) | 3 | 2 | fig-004154 | First Order Flametrooper with Neck Bracket | 13 | 4 |
| Detailed (9+ parts) | 5 | 3 | fig-000596 | Razar with Flat Silver Shoulder Armor | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-003088 | CyberByter | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-004244 | IG-88, Printed Head, Tile with Clip and 1x1 Round Plate on Back | 9 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-005626 | Equila with Shoulder Armor | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-005628 | Rizzo | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-005645 | Eglor | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-006291 | Evo with Datapad | 11 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-008394 | Unikitty, Dark Azure Foot, Closed Mouth | 14 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-008396 | Master Frown | 11 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-014029 | Guido, Light Aqua | 26 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-014145 | Susan | 10 | 3 |
| Detailed (9+ parts) | 5 | 3 | fig-015162 | Wolf Mask Warrior, Energy Claws | 15 | 3 |
| Simple (2-4 parts) | 1 | 1 | fig-002118 | Steve | 3 | 28 |
| Simple (2-4 parts) | 2 | 2 | fig-006478 | Creeper | 4 | 25 |
| Simple (2-4 parts) | 3 | 3 | fig-016580 | Kid, Bright Light Blue Torso, Blue Legs, Dark Orange Hair | 4 | 23 |
| Simple (2-4 parts) | 3 | 3 | fig-016582 | Medium Lavender Torso, Dark Azure Leg, Prosthetic Leg, Bright Light Yellow Hair | 4 | 23 |
| Standard (5-8 parts) | 1 | 1 | fig-002229 | Skeleton, Standard Face, Ball Joint Arms (3626b Head) | 6 | 41 |
| Standard (5-8 parts) | 2 | 2 | fig-002330 | Battle Droid, One Bent Arm, One Straight Arm | 5 | 37 |
| Standard (5-8 parts) | 3 | 3 | fig-000020 | Classic Spaceman, Red with Airtanks (3842a Helmet) | 5 | 34 |

### WF-03: LAG() — Year-over-Year (YoY) Catalog & Part Volume Growth (2010-2025)

| year_id | sets_released | prev_year_sets | yoy_sets_pct | total_parts | yoy_parts_pct |
| --- | --- | --- | --- | --- | --- |
| 2010 | 405 | 419 | -3.34 | 95395 | 16.38 |
| 2011 | 485 | 405 | 19.75 | 83131 | -12.86 |
| 2012 | 543 | 485 | 11.96 | 95803 | 15.24 |
| 2013 | 578 | 543 | 6.45 | 110886 | 15.74 |
| 2014 | 715 | 578 | 23.7 | 131077 | 18.21 |
| 2015 | 691 | 715 | -3.36 | 149331 | 13.93 |
| 2016 | 720 | 691 | 4.2 | 159291 | 6.67 |
| 2017 | 682 | 720 | -5.28 | 179230 | 12.52 |
| 2018 | 709 | 682 | 3.96 | 171999 | -4.03 |
| 2019 | 732 | 709 | 3.24 | 193152 | 12.3 |
| 2020 | 745 | 732 | 1.78 | 212544 | 10.04 |
| 2021 | 783 | 745 | 5.1 | 267501 | 25.86 |
| 2022 | 734 | 783 | -6.26 | 282850 | 5.74 |
| 2023 | 771 | 734 | 5.04 | 302610 | 6.99 |
| 2024 | 841 | 771 | 9.08 | 339603 | 12.22 |
| 2025 | 921 | 841 | 9.51 | 373455 | 9.97 |

### WF-04: LEAD() — Theme Hiatus & Revival Detection (Gaps >= 5 Years)

| parent_theme_name | last_year_before_hiatus | revival_year | gap_years |
| --- | --- | --- | --- |
| Hobby Sets | 1978 | 2003 | 25 |
| Vikings | 2006 | 2025 | 19 |
| Scala | 1980 | 1997 | 17 |
| Indiana Jones | 2009 | 2023 | 14 |
| Disney | 2000 | 2010 | 10 |
| LEGO Brand Store | 1997 | 2007 | 10 |
| Pirates | 2015 | 2025 | 10 |
| Castle | 2016 | 2025 | 9 |
| Sculptures | 2007 | 2016 | 9 |
| Aquazone | 1999 | 2007 | 8 |
| Service Packs | 2001 | 2009 | 8 |
| Super Heroes Marvel | 2004 | 2012 | 8 |
| Books | 2000 | 2007 | 7 |
| Harry Potter | 2011 | 2018 | 7 |
| Mindstorms | 2013 | 2020 | 7 |

### WF-05: Running Totals — Cumulative Catalog Sets & Parts (1975-2025)

| year_id | sets_count | cumulative_sets | parts_count | cumulative_parts | pct_of_all_time_parts |
| --- | --- | --- | --- | --- | --- |
| 1975 | 40 | 40 | 5523 | 5523 | 0.54 |
| 1980 | 110 | 150 | 11616 | 17139 | 1.68 |
| 1985 | 168 | 318 | 18276 | 35415 | 3.47 |
| 1990 | 116 | 434 | 19021 | 54436 | 5.33 |
| 1995 | 190 | 624 | 24893 | 79329 | 7.77 |
| 2000 | 350 | 974 | 38164 | 117493 | 11.51 |
| 2005 | 344 | 1318 | 72603 | 190096 | 18.62 |
| 2010 | 405 | 1723 | 95395 | 285491 | 27.97 |
| 2015 | 691 | 2414 | 149331 | 434822 | 42.6 |
| 2020 | 745 | 3159 | 212544 | 647366 | 63.42 |
| 2025 | 921 | 4080 | 373455 | 1020821 | 100.0 |

### WF-06: 5-Year Moving Average — Smoothing Set Complexity & Minifig Density

| year_id | avg_parts_per_set | ma5_avg_parts | pct_sets_with_minifigs | ma5_minifig_pct |
| --- | --- | --- | --- | --- |
| 2000 | 109.0 | 109.0 | 39.4 | 39.4 |
| 2001 | 101.9 | 105.5 | 24.0 | 31.7 |
| 2002 | 107.4 | 106.1 | 29.0 | 30.8 |
| 2003 | 172.7 | 122.8 | 28.1 | 30.1 |
| 2004 | 163.1 | 130.8 | 19.3 | 28.0 |
| 2005 | 211.1 | 151.2 | 23.8 | 24.8 |
| 2006 | 233.6 | 177.6 | 29.5 | 25.9 |
| 2007 | 273.9 | 210.9 | 37.9 | 27.7 |
| 2008 | 264.8 | 229.3 | 41.7 | 30.4 |
| 2009 | 195.6 | 235.8 | 39.4 | 34.5 |
| 2010 | 235.5 | 240.7 | 45.9 | 38.9 |
| 2011 | 171.4 | 228.2 | 59.0 | 44.8 |
| 2012 | 176.4 | 208.7 | 65.0 | 50.2 |
| 2013 | 191.8 | 194.1 | 57.8 | 53.4 |
| 2014 | 183.3 | 191.7 | 50.8 | 55.7 |
| 2015 | 216.1 | 187.8 | 56.6 | 57.8 |
| 2016 | 221.2 | 197.8 | 58.2 | 57.7 |
| 2017 | 262.8 | 215.0 | 62.9 | 57.3 |
| 2018 | 242.6 | 225.2 | 62.8 | 58.3 |
| 2019 | 263.9 | 241.3 | 61.2 | 60.3 |
| 2020 | 285.3 | 255.2 | 57.6 | 60.5 |
| 2021 | 341.6 | 279.2 | 58.1 | 60.5 |
| 2022 | 385.4 | 303.8 | 56.1 | 59.2 |
| 2023 | 392.5 | 333.7 | 60.4 | 58.7 |
| 2024 | 403.8 | 361.7 | 57.9 | 58.0 |
| 2025 | 405.5 | 385.8 | 56.1 | 57.7 |

### WF-07: Partitioned Running Total — Cumulative Milestone Progress per

| parent_theme_name | year_id | yearly_sets | cum_sets | pct_lifetime_sets |
| --- | --- | --- | --- | --- |
| City | 2005 | 23 | 23 | 2.7 |
| City | 2010 | 28 | 150 | 17.8 |
| City | 2015 | 37 | 317 | 37.5 |
| City | 2020 | 52 | 554 | 65.6 |
| City | 2025 | 60 | 845 | 100.0 |
| Collectible Minifigures | 2010 | 33 | 38 | 4.8 |
| Collectible Minifigures | 2015 | 49 | 301 | 38.1 |
| Collectible Minifigures | 2020 | 49 | 603 | 76.4 |
| Collectible Minifigures | 2025 | 36 | 789 | 100.0 |
| Duplo | 2000 | 42 | 524 | 38.3 |
| Duplo | 2005 | 47 | 754 | 55.1 |
| Duplo | 2010 | 38 | 919 | 67.2 |
| Duplo | 2015 | 37 | 1098 | 80.3 |
| Duplo | 2020 | 23 | 1251 | 91.4 |
| Duplo | 2025 | 27 | 1368 | 100.0 |
| Educational and Dacta | 2000 | 11 | 368 | 38.4 |
| Educational and Dacta | 2005 | 17 | 549 | 57.2 |
| Educational and Dacta | 2010 | 19 | 648 | 67.6 |
| Educational and Dacta | 2015 | 30 | 870 | 90.7 |
| Educational and Dacta | 2020 | 22 | 922 | 96.1 |
| Educational and Dacta | 2025 | 14 | 959 | 100.0 |
| Star Wars | 2000 | 16 | 29 | 3.0 |
| Star Wars | 2005 | 26 | 124 | 12.9 |
| Star Wars | 2010 | 26 | 237 | 24.7 |
| Star Wars | 2015 | 67 | 441 | 46.0 |
| Star Wars | 2020 | 45 | 733 | 76.5 |
| Star Wars | 2025 | 49 | 958 | 100.0 |

### WF-08: FIRST_VALUE() & LAST_VALUE() — Debut vs Latest Year Avg Set Size

| parent_theme_name | debut_year | debut_avg_parts | latest_year | latest_avg_parts | active_years | complexity_shift_parts |
| --- | --- | --- | --- | --- | --- | --- |
| Town | 1978 | 96.3 | 2008 | 2011.0 | 30 | 1914.7 |
| Universal Building Set | 1975 | 88.0 | 2002 | 1200.0 | 27 | 1112.0 |
| FIRST LEGO League | 2000 | 177.0 | 2025 | 827.3 | 26 | 650.3 |
| Technic | 1977 | 236.0 | 2025 | 689.4 | 49 | 453.4 |
| Star Wars | 1999 | 237.0 | 2025 | 603.8 | 27 | 366.8 |
| Creator | 1999 | 99.0 | 2025 | 411.2 | 27 | 312.2 |
| Legoland Parks | 2000 | 76.5 | 2025 | 323.0 | 21 | 246.5 |
| Seasonal | 1977 | 68.0 | 2025 | 254.7 | 38 | 186.7 |
| City | 2005 | 126.3 | 2025 | 276.2 | 21 | 149.9 |
| Other | 1999 | 50.5 | 2025 | 182.0 | 27 | 131.5 |
| Promotional | 1976 | 45.0 | 2025 | 110.2 | 40 | 65.2 |
| LEGO Brand Store | 1992 | 6.0 | 2025 | 67.6 | 21 | 61.6 |
| Duplo | 1975 | 21.0 | 2025 | 46.0 | 51 | 25.0 |
| Service Packs | 1977 | 5.2 | 2013 | 30.0 | 29 | 24.8 |
| Books | 1980 | 1.5 | 2025 | 19.7 | 30 | 18.2 |

### WF-09: NTILE(4) — Part-Count Quartiles by Decade

| decade | q1_max_parts | median_max_parts | q3_max_parts | p100_max_parts | total_sets |
| --- | --- | --- | --- | --- | --- |
| 1970 | 20 | 55 | 159 | 982 | 399 |
| 1980 | 8 | 33 | 101 | 1534 | 1214 |
| 1990 | 18 | 41 | 137 | 2542 | 2104 |
| 2000 | 19 | 50 | 168 | 5922 | 3768 |
| 2010 | 19 | 62 | 229 | 10001 | 6260 |
| 2020 | 23 | 116 | 388 | 11695 | 4795 |

### WF-10: PERCENT_RANK() & CUME_DIST() — Top 0.1% Most Widely Reused Minifigures

| fig_num | fig_name | num_parts | total_sets_appeared | pct_rank | cume_dist |
| --- | --- | --- | --- | --- | --- |
| fig-002229 | Skeleton, Standard Face, Ball Joint Arms (3626b Head) | 6 | 41 | 1.0 | 1.0 |
| fig-002330 | Battle Droid, One Bent Arm, One Straight Arm | 5 | 37 | 0.9999 | 0.9999 |
| fig-000020 | Classic Spaceman, Red with Airtanks (3842a Helmet) | 5 | 34 | 0.9999 | 0.9999 |
| fig-001127 | Classic Spaceman, White with Airtanks (3842a Helmet) | 5 | 31 | 0.9998 | 0.9998 |
| fig-002118 | Steve | 3 | 28 | 0.9997 | 0.9997 |
| fig-006478 | Creeper | 4 | 25 | 0.9997 | 0.9997 |
| fig-016580 | Kid, Bright Light Blue Torso, Blue Legs, Dark Orange Hair | 4 | 23 | 0.9996 | 0.9996 |
| fig-016582 | Medium Lavender Torso, Dark Azure Leg, Prosthetic Leg, Bright Light Yellow Hair | 4 | 23 | 0.9996 | 0.9996 |
| fig-001683 | Alex | 3 | 22 | 0.9994 | 0.9995 |
| fig-016937 | Store Employee, Black Suit, No LEGO Logo, Dark Brown Hair | 4 | 22 | 0.9994 | 0.9995 |
| fig-000359 | Johnny Thunder (Desert) | 4 | 21 | 0.9992 | 0.9994 |
| fig-001714 | Chewbacca, Dark Brown - Long Lines on Legs on Inside | 3 | 21 | 0.9992 | 0.9994 |
| fig-006477 | Zombie | 3 | 21 | 0.9992 | 0.9994 |
| fig-000285 | Man, Blue Shirt, Blue Legs, Red Hard Hat | 4 | 20 | 0.9992 | 0.9992 |
| fig-000225 | Policeman, Black Suit with Pocket and Badge, White Hat (3626a Head) | 4 | 19 | 0.9991 | 0.9991 |
| fig-000124 | Chewbacca, Reddish Brown | 3 | 18 | 0.999 | 0.9991 |
| fig-010827 | Spider-Man, Printed Arms | 3 | 18 | 0.999 | 0.9991 |

## Script: `04_mini_project_analytics_report.sql`

### Q1: Top 10 Parent Themes by Catalog Volume, Total Parts, and Complexity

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

### Q2: Year-over-Year (YoY) Catalog Growth & Top 10 Peak Expansion Years

| year_id | sets_released | prev_sets | yoy_sets_growth_pct | total_parts | yoy_parts_growth_pct | avg_parts_per_set |
| --- | --- | --- | --- | --- | --- | --- |
| 2015 | 691 | 715 | -3.36 | 149331 | 13.93 | 216.1 |
| 2016 | 720 | 691 | 4.2 | 159291 | 6.67 | 221.2 |
| 2017 | 682 | 720 | -5.28 | 179230 | 12.52 | 262.8 |
| 2018 | 709 | 682 | 3.96 | 171999 | -4.03 | 242.6 |
| 2019 | 732 | 709 | 3.24 | 193152 | 12.3 | 263.9 |
| 2020 | 745 | 732 | 1.78 | 212544 | 10.04 | 285.3 |
| 2021 | 783 | 745 | 5.1 | 267501 | 25.86 | 341.6 |
| 2022 | 734 | 783 | -6.26 | 282850 | 5.74 | 385.4 |
| 2023 | 771 | 734 | 5.04 | 302610 | 6.99 | 392.5 |
| 2024 | 841 | 771 | 9.08 | 339603 | 12.22 | 403.8 |
| 2025 | 921 | 841 | 9.51 | 373455 | 9.97 | 405.5 |

### Q3: Minifigure Reuse / Repeat-Appearance Rate

| reuse_tier | minifigure_count | pct_of_minifigs | total_appearances | pct_of_appearances | avg_parts_per_fig |
| --- | --- | --- | --- | --- | --- |
| 1. Exclusive (1 set) | 12725 | 80.59 | 12725 | 57.53 | 4.96 |
| 2. Limited Reuse (2-4 sets) | 2692 | 17.05 | 6544 | 29.58 | 4.68 |
| 3. Recurring (5-9 sets) | 310 | 1.96 | 1847 | 8.35 | 4.45 |
| 4. Evergreen Staple (10+ sets) | 63 | 0.4 | 1004 | 4.54 | 4.24 |

### Q4: Theme Cohort Retention by Debut Decade (1970s-2010s)

| cohort_debut | cohort_size | retained_plus_10y_pct | retained_plus_20y_pct | retained_plus_30y_pct | active_in_2020s_pct |
| --- | --- | --- | --- | --- | --- |
| 1970s | 19 | 78.9 | 68.4 | 68.4 | 31.6 |
| 1980s | 3 | 100.0 | 100.0 | 66.7 | 66.7 |
| 1990s | 19 | 78.9 | 36.8 | 31.6 | 31.6 |
| 2000s | 37 | 51.4 | 37.8 | NULL | 37.8 |
| 2010s | 42 | 31.0 | NULL | NULL | 31.0 |

### Q5: Pareto (80/20) Concentration — How Many Parent Themes Drive 80% of Parts?

| theme_rank | parent_theme_name | total_sets | total_parts | cum_parts_pct | pct_of_themes |
| --- | --- | --- | --- | --- | --- |
| 1 | Star Wars | 958 | 398280 | 9.41 | 0.69 |
| 2 | Technic | 550 | 301842 | 16.54 | 1.39 |
| 3 | Creator | 576 | 224775 | 21.85 | 2.08 |
| 4 | City | 845 | 213054 | 26.88 | 2.78 |
| 5 | Educational and Dacta | 959 | 172523 | 30.95 | 3.47 |
| 6 | Ninjago | 622 | 171535 | 35.0 | 4.17 |
| 7 | Friends | 616 | 152660 | 38.61 | 4.86 |
| 8 | Icons | 67 | 148241 | 42.11 | 5.56 |
| 9 | Super Heroes Marvel | 360 | 118819 | 44.92 | 6.25 |
| 10 | LEGO Ideas and CUUSOO | 93 | 111898 | 47.56 | 6.94 |
| 11 | BrickLink Designer Program | 53 | 109916 | 50.16 | 7.64 |
| 12 | Harry Potter | 182 | 109678 | 52.75 | 8.33 |
| 13 | Disney | 259 | 91261 | 54.9 | 9.03 |
| 14 | Seasonal | 505 | 91022 | 57.05 | 9.72 |
| 15 | Town | 643 | 84736 | 59.05 | 10.42 |
| 16 | Super Heroes DC | 243 | 79921 | 60.94 | 11.11 |
| 17 | LEGO Art | 23 | 64000 | 62.45 | 11.81 |
| 18 | Universal Building Set | 365 | 63193 | 63.94 | 12.5 |
| 19 | Minecraft | 175 | 54439 | 65.23 | 13.19 |
| 20 | Modular Buildings | 21 | 53287 | 66.49 | 13.89 |
| 21 | Make & Create | 107 | 52854 | 67.74 | 14.58 |
| 22 | FIRST LEGO League | 57 | 52359 | 68.97 | 15.28 |
| 23 | Monkie Kid | 58 | 50344 | 70.16 | 15.97 |
| 24 | Duplo | 1368 | 49819 | 71.34 | 16.67 |
| 25 | Space | 315 | 49235 | 72.5 | 17.36 |
| 26 | Architecture | 62 | 48020 | 73.64 | 18.06 |
| 27 | Super Mario | 154 | 47603 | 74.76 | 18.75 |
| 28 | Castle | 256 | 43965 | 75.8 | 19.44 |
| 29 | Racers | 266 | 43376 | 76.82 | 20.14 |
| 30 | Classic | 76 | 40698 | 77.79 | 20.83 |
| 31 | LEGO Exclusive | 77 | 40069 | 78.73 | 21.53 |
| 32 | Other | 265 | 39962 | 79.68 | 22.22 |
| 33 | Brickheadz | 181 | 39023 | 80.6 | 22.92 |

### Q6: 50-Year Complexity & Color Palette Shift Across Eras

| era_label | total_sets | avg_parts | avg_unique_colors | pct_with_minifigs | mega_sets_1000_plus | mega_set_share_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1975-1989 Classic Era | 1613 | 97.5 | 4.6 | 32.4 | 1 | 0.06 |
| 1990-2004 Expansion Era | 4182 | 128.1 | 6.7 | 33.7 | 63 | 1.51 |
| 2005-2014 Modern Era | 4416 | 205.9 | 9.2 | 47.7 | 174 | 3.94 |
| 2015-2025 Contemporary Era | 8329 | 316.0 | 12.9 | 58.8 | 625 | 7.5 |

### Q7: Theme Longevity & Continuity — Top 15 Longest-Running Parent Themes

| parent_theme_name | first_year | last_year | span_years | active_years | continuity_pct | total_sets |
| --- | --- | --- | --- | --- | --- | --- |
| Duplo | 1975 | 2025 | 51 | 51 | 100.0 | 1368 |
| Technic | 1977 | 2025 | 49 | 49 | 100.0 | 550 |
| Educational and Dacta | 1976 | 2025 | 50 | 47 | 94.0 | 959 |
| Promotional | 1976 | 2025 | 50 | 40 | 80.0 | 346 |
| Seasonal | 1977 | 2025 | 49 | 38 | 77.6 | 505 |
| Castle | 1978 | 2025 | 48 | 35 | 72.9 | 256 |
| Space | 1979 | 2015 | 37 | 31 | 83.8 | 315 |
| Town | 1978 | 2008 | 31 | 30 | 96.8 | 643 |
| Books | 1980 | 2025 | 46 | 30 | 65.2 | 529 |
| Service Packs | 1977 | 2013 | 37 | 29 | 78.4 | 501 |
| Gear | 1997 | 2025 | 29 | 28 | 96.6 | 586 |
| Star Wars | 1999 | 2025 | 27 | 27 | 100.0 | 958 |
| Creator | 1999 | 2025 | 27 | 27 | 100.0 | 576 |
| Universal Building Set | 1975 | 2002 | 28 | 27 | 96.4 | 365 |
| Other | 1999 | 2025 | 27 | 27 | 100.0 | 265 |

### Q8: Sub-Theme Dominance Inside the Top 8 Parent Themes

| parent_theme_name | top_subtheme | sets_count | subtheme_parts | share_of_parent_parts_pct |
| --- | --- | --- | --- | --- |
| Star Wars | Star Wars | 909 | 272945 | 68.5 |
| Technic | Technic | 412 | 274407 | 90.9 |
| Creator | Creator 3-in-1 | 243 | 89704 | 39.9 |
| City | City | 178 | 47562 | 22.3 |
| Educational and Dacta | Serious Play | 20 | 36532 | 21.2 |
| Ninjago | Ninjago | 590 | 150175 | 87.5 |
| Friends | Friends | 616 | 152660 | 100.0 |
| Icons | Icons | 67 | 148241 | 100.0 |

### Q9: Minifigure-Driven vs Pure Display/Engineering Themes (Min 100 Sets)

| category | parent_theme_name | total_sets | avg_parts | pct_sets_with_minifigs | minifigs_per_100_parts |
| --- | --- | --- | --- | --- | --- |
| Highest Minifig Share | Collectible Minifigures | 789 | 8.6 | 98.5 | 13.069 |
| Highest Minifig Share | Space | 315 | 156.3 | 96.2 | 1.241 |
| Highest Minifig Share | City | 845 | 252.1 | 95.3 | 1.034 |
| Highest Minifig Share | Minecraft | 175 | 311.1 | 94.3 | 0.799 |
| Highest Minifig Share | Ninjago | 622 | 275.8 | 92.3 | 0.906 |
| Lowest Minifig Share (Display/Tech) | Super Mario | 154 | 309.1 | 0.0 | 0.0 |
| Lowest Minifig Share (Display/Tech) | Brickheadz | 181 | 215.6 | 0.0 | 0.0 |
| Lowest Minifig Share (Display/Tech) | Primo | 137 | 8.9 | 0.0 | 0.0 |
| Lowest Minifig Share (Display/Tech) | Duplo | 1368 | 36.4 | 0.1 | 0.006 |
| Lowest Minifig Share (Display/Tech) | Service Packs | 501 | 14.1 | 0.4 | 0.141 |

### Q10: Catalog Data Quality & Reconciliation Audit

| audit_check | result |
| --- | --- |
| 1. Raw vs Fact Set Count Match | PASS (18540 sets) |
| 2. Consolidated Duplicate Theme Pairs in dim_theme | PASS (2 consolidated pairs: Technic; Creator) |
| 3. Theme Set-Count Reconciliation Mismatches | PASS (0 mismatches across all 462 themes) |
| 4. Sets with 0 Recorded Unique Colors | INFO (254 sets have num_unique_colors = 0) |
