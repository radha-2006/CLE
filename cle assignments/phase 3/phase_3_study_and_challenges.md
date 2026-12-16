# Phase 3: What I Studied & Challenges I Faced

**Topic:** Big Data & Distributed Computing Concepts (Week 4)  
**Inputs Used:** Phase 2 CSV outputs (`api_posts_cleaned.csv`, `lego_minifigs_enriched.csv`) and Phase 1 LEGO Sets dataset (18,540 rows, along with a 20x scaled dataset of 370,800 rows).

---

## 1. What Topics I Studied

- **Why Single-Machine Processing Becomes Difficult:** Learned why tools like pandas may struggle when datasets become very large. Large datasets require more RAM, and reading and processing everything on one machine can become slow.

- **Distributed Computing Basics:** Understood three important concepts:
  - **Partitioning:** Dividing a large dataset into smaller parts.
  - **Parallelism:** Multiple workers processing their assigned data at the same time.
  - **Shuffling:** Moving data between workers when records need to be grouped or joined. This can slow down processing because of network communication and disk usage.

- **HDFS Concepts:** Learned how HDFS divides large files into smaller blocks (commonly 128 MB) and stores copies across different machines (usually 3 replicas). This helps protect data if a machine fails.

- **CAP Theorem and Batch vs Streaming:** Learned about Consistency, Availability and Partition Tolerance in distributed databases. Also understood the difference between batch processing, which handles data in groups, and streaming, which processes continuously arriving data.

- **Big Data File Formats:** Studied CSV, Parquet, ORC and Avro and understood where each format is useful. Learned how Parquet and ORC improve performance through:
  - Better compression using Snappy, Gzip and Zstd.
  - Reading only the required columns (column projection).
  - Skipping unnecessary data using predicate pushdown.
  - Handling changes in the data structure through schema evolution.

- **Data Lake, Data Warehouse and Lakehouse:** Learned how a Lakehouse combines the storage benefits of a Data Lake with features like ACID transactions, schema enforcement and data management. Also studied the Bronze, Silver and Gold layers used in Databricks.

---

## 2. What I Built

1. **`phase_3_concepts_guide.md` and `learning_journal.md`** – Prepared a simple study guide covering the main concepts and a short summary of Databricks Lakehouse architecture.

2. **`src/01_csv_vs_parquet_orc_benchmark.py`** – Converted CSV files into Parquet and ORC formats and compared their file sizes and reading speeds using different compression methods. Also tested reading selected columns, predicate pushdown, folder partitioning and schema evolution using 370,800 rows.

3. **`src/02_distributed_concepts_sim.py`** – Created a simulation to understand how data is divided among workers, how filtering works without shuffling, how GROUP BY requires data movement and how uneven data distribution affects workers.

4. **`tests/test_phase3.py`** – Wrote unit tests to check the implementation. Both tests passed (2/2).

---

## 3. Challenges I Faced & How I Fixed Them

### Challenge 1: ORC File Reading Error on Windows

- **Problem:** I was able to write ORC files, but got an error while reading them using `pyarrow.orc.read_table()`. It could not find the required UTC timezone folder.
- **How I fixed it:** I found that PyArrow needed the timezone database location. I set the `TZDIR` environment variable to the `tzdata/zoneinfo` folder installed in Python. After that, ORC files could be read successfully.

### Challenge 2: Schema Evolution Error in Parquet Files

- **Problem:** I added a new column called `designer_note` to the 2020 partition. When reading all the partition folders together, PyArrow failed because it was using the schema from the first partition, which did not contain this column.
- **How I fixed it:** I used `pa.unify_schemas()` to combine the schemas from all Parquet files. This allowed older files to load with `NULL` values for the new column instead of producing an error.

### Challenge 3: Parquet Did Not Show Much Improvement on Small Datasets

- **Problem:** When I compared CSV and Parquet using a dataset with only 100 rows, their reading times were almost the same. CSV took 1.09 ms, while Parquet took 2.25 ms.
- **How I fixed it:** I increased the dataset size by 20 times and tested it with 370,800 rows. The CSV file was 45.23 MB, while Parquet with Zstd compression reduced it to just 2.97 MB, around 15.21 times smaller. Parquet with Snappy, using column projection and predicate pushdown, took 32.1 ms compared to 807.85 ms for CSV.
- **What I learned:** Parquet shows more benefits when working with larger datasets, especially when reading selected columns and applying filters.

### Challenge 4: Understanding Shuffle and Data Skew

- **Problem:** I wanted to understand how much data moves between workers during different operations.
- **What I observed:** In my 4-worker simulation, filtering LEGO sets with `num_parts >= 1000` did not require any data movement between workers. However, `GROUP BY parent_theme` required around 74.1% of the rows to be shuffled, which involved approximately 1,287.8 KB of data.
- **How I understood it:** Some themes, such as Duplo and Star Wars, have many more records than smaller themes. Because of this, one worker received 1.31 times the average workload.
- **What I learned:** Uneven data distribution can slow down processing. Reducing unnecessary shuffling and handling data skew are important when working with Spark.

---

## 4. Key Takeaway

This phase helped me understand how large datasets are stored and processed across multiple machines. Through my experiments, I got a better idea of why Parquet and ORC are useful, how partitioning and shuffling work, and why data skew affects performance. I also understood the basics of HDFS, distributed databases and Databricks Lakehouse architecture.

The hands-on experiments helped me connect the theoretical concepts with actual results instead of just learning the definitions.
