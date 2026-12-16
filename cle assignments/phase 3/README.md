# Phase 3 (Week 4): Big Data & Distributed Computing Concepts

This folder completes **Phase 3** of the Data Engineering Roadmap, bridging Phase 2 (`pandas`/Python) into Apache Spark & Databricks (Phases 4–6).

---

## Folder Structure

```text
phase 3/
├── README.md                                  # Roadmap checklist & instructions
├── phase_3_concepts_guide.md                  # Simple-English guide for all 6 Core Topics
├── learning_journal.md                        # Hands-On #2 (Databricks Lakehouse summary) + notes
├── src/
│   ├── 01_csv_vs_parquet_orc_benchmark.py     # Hands-On #1: CSV -> Parquet/ORC size, speed, pushdown & schema evolution
│   └── 02_distributed_concepts_sim.py         # Chunked I/O, partitioning, shuffle cost & data skew simulator
├── tests/
│   └── test_phase3.py                         # Unit tests for format conversion, schema evolution & shuffle math
└── output/
    ├── api_posts_cleaned.parquet              # Phase 2 CSV converted to Parquet
    ├── lego_minifigs_enriched.parquet         # Phase 2 minifigs CSV converted to Parquet
    ├── lego_sets_1975_2025.parquet / .orc     # Phase 1 LEGO sets converted to Parquet & ORC
    ├── lego_sets_partitioned_parquet/         # Hive-partitioned Parquet (`decade=1970`..`2020`) + schema evolution
    ├── format_benchmark_report.md             # Measured sizes, codecs, column projection & pushdown timings
    └── distributed_concepts_report.md         # Chunked streaming, shuffle % & data skew results
```

---

## Roadmap Coverage Checklist

- [x] **Core Topics** ([phase_3_concepts_guide.md](phase_3_concepts_guide.md)):
  - Why single-machine processing breaks down (RAM & I/O bottlenecks)
  - Distributed computing basics (partitioning, parallelism, shuffling)
  - HDFS concepts (blocks, replication, data locality)
  - CAP theorem & Batch vs Streaming processing
  - Big data file formats (Parquet vs ORC vs Avro, compression, columnar pruning, schema evolution)
  - Data Lake vs Data Warehouse vs Lakehouse
- [x] **Hands-On #1**: Converted Phase 2 CSV outputs (`api_posts_cleaned.csv`, `lego_minifigs_enriched.csv`) and LEGO sets into Parquet (`snappy`/`gzip`/`zstd`) & ORC, benchmarked file sizes, full reads, 2-column projection, predicate pushdown, Hive partitioning, and schema evolution ([src/01_csv_vs_parquet_orc_benchmark.py](src/01_csv_vs_parquet_orc_benchmark.py)).
- [x] **Hands-On #2**: Read Databricks' Lakehouse architecture blog post and summarized it in 3–4 lines in plain words ([learning_journal.md](learning_journal.md)).

---

## How to Run

```powershell
cd "c:\Users\radha\Downloads\cle assignments\phase 3"
python src\01_csv_vs_parquet_orc_benchmark.py
python src\02_distributed_concepts_sim.py
python -m unittest discover -s tests -v
```
