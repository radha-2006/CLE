# Phase 4: Spark Core in My Own Words

### 1. Spark Architecture

I learned how Spark works internally. The **Driver** runs the main program and creates the execution plan. The **Cluster Manager** manages resources, and **Executors** perform the actual tasks on data partitions.

When using `local[*]`, Spark runs on my laptop using the available CPU cores, but the main roles remain the same.

### 2. Lazy Evaluation

Spark does not execute every operation immediately. Transformations like `filter()`, `withColumn()` and `groupBy()` only create the execution plan.

The actual processing starts when we call an action like `count()`, `show()`, `collect()` or `write()`.

In my `01_basics.py` experiment, I observed that creating the plan took very little time, while the actual work happened when `count()` was called.

### 3. Narrow and Wide Transformations

I learned that Spark transformations are mainly divided into two types:

- **Narrow Transformations:** Operations like `filter()`, `select()` and `withColumn()` that work within existing partitions without moving data between workers.
- **Wide Transformations:** Operations like `groupBy()`, `join()`, `distinct()` and `orderBy()` that may require data to move between partitions. This process is called shuffling.

I also learned that shuffle operations can be identified as `Exchange` in the `explain()` output.

### 4. Jobs, Stages and Tasks

I understood how Spark divides its work:

- **Job:** Created when an action is executed.
- **Stage:** A job is divided into stages, usually at shuffle boundaries.
- **Task:** Each stage contains tasks that process individual partitions.

I also learned that Adaptive Query Execution (AQE) can change the execution plan while a query is running, so the Spark UI may show multiple jobs for a single query.

### 5. Why Shuffling Is Expensive

Shuffling takes more time because data needs to be written, transferred across the network and read again.

I learned that we can reduce unnecessary data movement by filtering rows early and selecting only the columns we need.

Spark also performs partial aggregation before shuffling in operations like `groupBy()`, which helps reduce the amount of data transferred.

### 6. Joins in Spark

I learned about Broadcast Joins. When one table is very small, Spark can send a copy of that table to all executors instead of shuffling the larger table.

In my experiment, the `themes` table was small, so Spark could use a Broadcast Hash Join.

I checked the execution plan using `explain()` in `02_groupby_ui.py` to understand which join strategy Spark selected.

### 7. RDD vs DataFrame vs Dataset

I studied the differences between these three:

- **RDD:** A low-level distributed collection of data. It does not provide the same schema-based optimization as DataFrames.
- **DataFrame:** Stores data in rows and columns with a defined schema. Spark can optimize its operations using Catalyst.
- **Dataset:** Provides type safety along with optimization. It is mainly available in Scala and Java.

### 8. Catalyst and Tungsten

I learned that Spark uses two important components to improve performance:

- **Catalyst Optimizer:** Improves the query plan by removing unnecessary columns, pushing filters closer to the data source and choosing suitable join strategies.
- **Tungsten:** Improves how Spark uses memory and CPU through efficient data processing and code generation.

### 9. Cache and Persist

I learned that `cache()` and `persist()` are useful when the same DataFrame is used multiple times. Instead of calculating everything again, Spark can reuse the stored data.

However, caching is not useful if the DataFrame is used only once because storing and managing it also takes resources.

After finishing the work, we should use `unpersist()` to release the cached data.

In my `03_shuffle_and_cache.py` experiment, I increased the dataset size because caching benefits were difficult to notice with only 18,000 rows.

---

### 10. What I Still Need to Understand Better

I need more practice with the Spark UI, especially understanding how stages and tasks are connected, identifying shuffle read and shuffle write, and understanding why some tasks take longer than others.

I also want to get a better understanding of how AQE changes the execution plan and how to identify performance issues such as data skew.

---

## Key Takeaway

This phase helped me understand how Spark processes data internally. I learned about its architecture, lazy evaluation, transformations, actions, jobs, stages, tasks and shuffling. I also understood how Spark improves performance using Catalyst, Tungsten, broadcast joins and caching.

The hands-on experiments helped me connect the concepts with Spark execution plans and the Spark UI.
