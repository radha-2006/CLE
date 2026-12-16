# Phase 1: What I Studied & Challenges I Faced

**Topic:** SQL – From Basics to Advanced (Weeks 1–2)  
**Dataset Used:** LEGO Catalog Dataset (1975–2025) – 18,540 sets, 464 theme rows and 15,790 minifigures.

---

## 1. What Topics I Studied

- **SQL Basics:** Learned how to retrieve, filter, sort and group data using `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, `HAVING` and `DISTINCT`.

- **SQL Joins:** Practiced all six types of joins: `INNER`, `LEFT`, `RIGHT`, `FULL OUTER`, `SELF` and `CROSS JOIN`. Used them to combine different LEGO tables, compare themes and find missing records.

- **Subqueries and CTEs:** Learned how to break complex queries into smaller steps using subqueries and `WITH` clauses. Also practiced recursive CTEs to generate calendar years from 1975 to 2025.

- **Window Functions:** Learned to perform calculations across rows without grouping everything into one result. Practiced `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `LAG()`, `LEAD()`, running totals, moving averages and ranking functions like `NTILE()` and `PERCENT_RANK()`.

- **Set Operations:** Practiced `UNION`, `UNION ALL`, `INTERSECT` and `EXCEPT` to combine and compare query results, such as finding themes that were active in different time periods.

- **Data Modeling:** Learned database normalization (1NF, 2NF and 3NF) and Star Schema. Created dimension tables like `dim_theme`, `dim_year` and `dim_parent_theme`, along with fact tables for sets and minifigures.

- **Database Management and Performance:** Practiced creating tables, adding constraints, managing transactions using `COMMIT`, `ROLLBACK` and `SAVEPOINT`, creating indexes and checking query performance using `EXPLAIN QUERY PLAN`.

---

## 2. What I Built

- Loaded all 3 LEGO CSV files into a local SQLite database named `lego_1975_2025.db`.
- Created 4 SQL scripts containing a total of 68 SQL statements:
  1. **`sql/01_ddl_and_data_modeling.sql`** – Created the database structure, tables, constraints and indexes.
  2. **`sql/02_core_topics_practice.sql`** – Practiced SQL basics, joins, subqueries, CTEs and set operations.
  3. **`sql/03_window_functions_10_queries.sql`** – Wrote 10 queries using different window functions.
  4. **`sql/04_mini_project_analytics_report.sql`** – Created a 10-question LEGO Catalog and Product Analytics report using SQL.

- Saved the query results in `output/report_results.md` for reference and verification.

---

## 3. Challenges I Faced & How I Fixed Them

### Challenge 1: Duplicate Theme Names Causing Incorrect Join Results

- **Problem:** While working with the LEGO themes table, I found that some theme names, such as Star Wars, Technic and Town, appeared under multiple parent themes. Joining tables using only `theme_name` could create duplicate records and incorrect counts.
- **How I fixed it:** I used both `theme_name` and `parent_theme_id` to create the `dim_theme` table. I also handled two duplicate theme pairs and reduced the data to 462 unique combinations. After checking the results against `fact_sets`, I found no count mismatches.
- **What I learned:** Always check for duplicate values in join columns before joining tables.

### Challenge 2: `LAST_VALUE()` Returning the Current Row Instead of the Final Year

- **Problem:** While using `LAST_VALUE()` to find the latest release year of each theme, I was getting the current row's year instead of the final year.
- **How I fixed it:** I learned that the default window frame ends at the current row. I added `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` to make the function consider the entire group.
- **What I learned:** Understanding window frames is important when working with SQL window functions.

### Challenge 3: Future Years Showing 0% Retention

- **Problem:** In my cohort retention analysis, some themes showed 0% retention for future periods, such as 2030. However, the dataset only contained records up to 2020.
- **How I fixed it:** I added a `CASE WHEN` condition to check whether the required year was available. If it was a future period, I returned `NULL` instead of `0.0%`.
- **What I learned:** Missing future data should not be treated as zero activity.

### Challenge 4: Working with SQLite Instead of PostgreSQL/MySQL

- **Problem:** The learning roadmap suggested using PostgreSQL or MySQL with an e-commerce dataset, but I was working with SQLite and a LEGO dataset.
- **How I handled it:** I adapted the SQL queries to work with SQLite while keeping the concepts applicable to other databases. I also converted the e-commerce questions into similar LEGO-related questions. For example, I used the third-largest LEGO set in each parent theme instead of the third-highest order per customer.
- **What I learned:** SQL concepts can be applied to different datasets and databases with some changes in syntax.

---

## 4. Key Takeaway

This phase gave me a good understanding of SQL, starting from basic queries and moving to advanced concepts like joins, CTEs, window functions and database design. Working with the LEGO dataset also helped me understand how to identify data issues, write accurate queries and verify results instead of just focusing on getting the query to execute.
