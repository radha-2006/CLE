# Phase 3 Learning Journal — Big Data & Distributed Concepts

## Hands-On #2: Understanding Databricks Lakehouse Architecture

I learned how Databricks Lakehouse combines the advantages of a data lake and a data warehouse. A data lake can store large amounts of data at a low cost, while a data warehouse provides better data management and reliability.

With Delta Lake, we can add features like ACID transactions, schema enforcement, time travel and data governance on top of cloud storage. This means we can use the same data for reporting, data processing and machine learning without maintaining separate copies.

I also learned about the Medallion Architecture, which organizes data into three layers:

- **Bronze:** Stores raw data as received from the source.
- **Silver:** Contains cleaned and processed data.
- **Gold:** Contains aggregated and business-ready data.

---

## Engineering Notes from Phase 3 Experiments

### Entry 1: Understanding CSV, Parquet and ORC

- **What I learned:** CSV stores data row by row, whereas Parquet and ORC store data column by column.
- **Experiment:** When reading only two columns (`set_num` and `num_parts`) from Parquet or ORC, the engine reads only those required columns instead of scanning the entire dataset.
- **Another observation:** Partitioning data by folders, such as `decade=2020/`, helps skip unnecessary data. Parquet statistics also help avoid reading files or data blocks that do not match the query conditions.
- **Takeaway:** Columnar formats like Parquet and ORC are more efficient for analytical queries because they reduce unnecessary data reading.

### Entry 2: Understanding Shuffle and Data Skew

- **What I learned:** A filter operation such as `num_parts >= 1000` can run independently on different workers without transferring data between them. This is called a map-only operation.
- **Experiment:** In my distributed simulation (`02_distributed_concepts_sim.py`), filtering required 0 bytes of network shuffle, while performing `GROUP BY parent_theme` required data to move between workers.
- **Problem observed:** LEGO themes have different numbers of sets. For example, Duplo has 1,368 sets and Star Wars has 958, while some smaller themes have fewer than 10 sets. When data is distributed unevenly, some workers receive much more data than others.
- **Takeaway:** This is called data skew. It can slow down Spark jobs because some workers take much longer to finish than others. Proper partitioning and handling skew are important for better performance.

---

## Key Takeaway

This phase helped me understand how big data systems store and process large amounts of data across multiple machines. I learned the importance of columnar file formats, partitioning, shuffle operations and data skew. I also gained a basic understanding of how Databricks Lakehouse and Delta Lake make data storage and processing more reliable.
