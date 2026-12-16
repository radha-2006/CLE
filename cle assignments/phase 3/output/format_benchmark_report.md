# Phase 3 — CSV vs Parquet vs ORC Benchmark Report

## 1. Phase 1 & Phase 2 CSV -> Parquet / ORC Conversions

| Dataset | CSV (KB) | Parquet Snappy (KB) | ORC (KB) | Parquet Compression | CSV Read (ms) | Parquet Read (ms) | ORC Read (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Phase 2 API Posts (100 rows) | 23.0 | 15.9 | 24.2 | 1.45x | 1.09 | 2.25 | 0.81 |
| Phase 2 Minifigs (15,790 rows) | 1806.7 | 540.5 | 1612.2 | 3.34x | 29.03 | 11.15 | 9.02 |
| Phase 1 LEGO Sets (18,540 rows) | 2207.3 | 642.9 | 1887.0 | 3.43x | 41.24 | 14.73 | 14.96 |

## 2. Scaled Benchmark (370,800 Rows = 20x LEGO Sets): Codecs & Column Projection

| Format | File Size (MB) | Size vs CSV | Full Read (ms) | 2-Column Read (ms) |
| --- | --- | --- | --- | --- |
| CSV (text, row-based) | 45.23 | 1.00x | 625.11 | 350.41 |
| Parquet (none) | 14.16 | 3.2x smaller | 244.28 | 148.09 |
| Parquet (snappy) | 6.04 | 7.48x smaller | 266.74 | 97.11 |
| Parquet (gzip) | 3.67 | 12.33x smaller | 237.58 | 102.37 |
| Parquet (zstd) | 2.97 | 15.21x smaller | 183.16 | 82.34 |
| ORC (columnar) | 38.08 | 1.19x smaller | 230.09 | 83.14 |

## 3. Predicate Pushdown + Column Projection (`year >= 2020`, 2 columns)

| Strategy | Read Time (ms) |
| --- | --- |
| CSV full scan + pandas filter (year >= 2020, 2 cols) | 807.85 |
| Parquet Snappy predicate pushdown + column projection | 32.1 |

## 4. Hive Partitioning & Schema Evolution Verification

- **Partitions Created:** `decade=1970, decade=1980, decade=1990, decade=2000, decade=2010, decade=2020`
- **2020s Partition Rows Read:** `4796`
- **Evolved Column (`designer_note`)**: `1` new row populated, `4795` historical rows safely read as `NULL`.
