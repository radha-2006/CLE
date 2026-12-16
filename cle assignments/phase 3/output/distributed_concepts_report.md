# Phase 3 — Distributed Computing Concepts Simulation Report

## 1. Full Load vs Chunked Out-of-Core Streaming

- **Dataset Rows:** `18540` (`chunk_size = 2000`, `10` chunks)
- **Full Load Time:** `47.6 ms` (RSS delta: `5.94 MB`)
- **Chunked Aggregation Time:** `80.0 ms` (exact parity verified)

## 2. Narrow (Map-Only) vs Wide (Shuffle) Transformation across 4 Workers

| Operation | Transformation Type | Rows Shuffled | Estimated Network I/O |
| --- | --- | --- | --- |
| Filter `num_parts >= 1000` (found `863` sets) | Narrow (Map-Only) | `0` | `0 KB` |
| `GROUP BY parent_theme` (Hash Partition) | Wide (Shuffle) | `13736` (`74.1%`) | `1287.8 KB` |

## 3. Worker Partition Balance & Data Skew (`hash(parent_theme) % 4`)

| Worker | Assigned Rows after Shuffle |
| --- | --- |
| worker_0 | 3593 |
| worker_1 | 4623 |
| worker_2 | 4265 |
| worker_3 | 6059 |

- **Skew Ratio (max worker / avg worker):** `1.31x` (caused by high-volume parent themes like `Duplo` and `Star Wars`).
