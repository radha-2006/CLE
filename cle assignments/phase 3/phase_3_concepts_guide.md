# Phase 3 (Week 4): Big Data & Distributed Computing Concepts

This phase focused on understanding how large amounts of data are stored and processed using distributed systems. I studied the basic concepts behind Apache Spark and Databricks and how they help when data becomes too large for a single computer.

---

## 1. Why Single-Machine Processing Becomes Difficult

For small datasets, tools like Python and pandas work well. For example, our LEGO dataset has around 18,540 rows and can easily be handled on a laptop.

But when data grows to 100 GB or even 10 TB, a single computer may not be enough.

There are two main problems:

1. **Memory (RAM) Problem:** Loading and processing large datasets requires a lot of memory. If the data is larger than the available RAM, the system becomes slow or may crash with an `OutOfMemoryError`.

2. **Processing Speed:** A single computer has limited CPU cores and disk speed. Processing billions of records can take a very long time.

**Solution:** Instead of using one powerful machine, we can divide the data across multiple machines and process it at the same time. This is called distributed computing.

---

## 2. Distributed Computing: Partitioning, Parallelism and Shuffling

I learned three important concepts:

- **Partitioning:** Dividing a large dataset into smaller parts so that different workers can process them.
- **Parallelism:** Multiple workers process their assigned partitions at the same time.
- **Shuffling:** Moving data between workers when records need to be grouped or joined.

For example, filtering LEGO sets with `num_parts >= 1000` can happen independently on each worker. But when we use `GROUP BY parent_theme`, data belonging to the same theme may need to move between workers.

Shuffling involves network communication and sometimes disk usage, which makes it more expensive than simple filtering.

**What I understood:** Reducing unnecessary shuffling is important for improving Spark performance.

---

## 3. HDFS: Blocks, Replication and Data Locality

I studied the basic working of HDFS (Hadoop Distributed File System).

- **Blocks:** Large files are divided into smaller blocks, commonly 128 MB, and stored across different machines.
- **Replication:** Copies of blocks are stored on multiple machines (usually 3 copies). If one machine fails, another copy can be used.
- **Data Locality:** Processing is preferably performed on the machine where the data is already stored. This reduces network data transfer.

I also learned that modern cloud platforms commonly use storage services like AWS S3, Google Cloud Storage and Azure Data Lake Storage instead of HDFS.

---

## 4. CAP Theorem and Batch vs Streaming

### CAP Theorem

I learned that CAP stands for:

- **Consistency (C):** Every read gets the latest available data.
- **Availability (A):** Every request receives a response.
- **Partition Tolerance (P):** The system continues working even when communication between machines fails.

During a network partition, a distributed system must make a trade-off between consistency and availability.

- **CP Systems:** Prioritize consistency, even if some requests cannot be served during a network failure. Examples: HBase and ZooKeeper.
- **AP Systems:** Prioritize availability and may return temporarily outdated data. Examples: Cassandra and DynamoDB.

### Batch vs Streaming Processing

| Batch Processing | Streaming Processing |
|---|---|
| Processes data in groups | Processes continuously arriving data |
| Runs at scheduled intervals | Runs continuously |
| Usually takes minutes or hours | Usually takes milliseconds or seconds |
| Used for daily reports and billing | Used for fraud detection and live dashboards |

**What I understood:** Batch processing is useful when immediate results are not required, while streaming is useful when data needs to be processed as it arrives.

---

## 5. Big Data File Formats: CSV, Parquet, ORC and Avro

I studied different file formats and their uses.

| Format | Storage Type | Common Use |
|---|---|---|
| CSV | Text, row-based | Simple data storage and sharing |
| JSON | Text, row-based structure | APIs and semi-structured data |
| Parquet | Columnar | Analytics and Spark processing |
| ORC | Columnar | Large-scale analytical queries |
| Avro | Row-based binary | Data exchange and streaming |

### Why Parquet and ORC Are Useful

Suppose a dataset has 50 columns, but we only need 2 columns for our query.

With CSV, the system generally has to scan and parse each row to retrieve the required values.

With Parquet and ORC, the system can read only the required columns. This reduces the amount of data read and improves query performance.

I also learned about compression, schema evolution and predicate pushdown, which help make data storage and processing more efficient.

---

## 6. Data Lake vs Data Warehouse vs Lakehouse

I learned the differences between these three storage architectures.

| Data Lake | Data Warehouse | Lakehouse |
|---|---|---|
| Stores raw data in different formats | Mainly stores structured data | Supports different types of data |
| Low-cost storage | Generally more expensive | Uses low-cost cloud storage |
| Limited transaction support by default | Strong transaction support | Supports ACID transactions through formats like Delta Lake |
| Used for raw data and ML | Used for reporting and analytics | Used for analytics, streaming and ML |

### Understanding Lakehouse

A Lakehouse combines the advantages of a Data Lake and a Data Warehouse.

For example, Databricks uses Delta Lake on top of cloud storage to provide features like ACID transactions, schema enforcement, time travel and better data management.

I also learned about the Medallion Architecture:

- **Bronze Layer:** Stores raw data.
- **Silver Layer:** Stores cleaned and transformed data.
- **Gold Layer:** Stores aggregated data ready for reporting and analysis.

---

## Key Takeaway

This phase helped me understand why distributed computing is needed when working with large datasets. I learned how data is divided across machines, how workers process it, why shuffling affects performance and how different file formats are used.

I also gained a basic understanding of HDFS, the CAP theorem, batch and streaming processing, and the differences between Data Lakes, Data Warehouses and Lakehouses. These concepts gave me a foundation for learning Apache Spark and Databricks in the next phase.