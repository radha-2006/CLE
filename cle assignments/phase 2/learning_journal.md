# **Phase 2 Learning Journal — Python for Data Engineering**

### **Entry 1: SQL vs Pandas Moving Average**

- **What went wrong:** My SQL and Pandas results for the 5-year moving average were different for the year 2000. SQL gave `125.0`, while Pandas gave `109.0`.
- **Why it happened:** SQL started calculating from 2000, but Pandas included the previous years (1996–1999) before calculating the average.
- **What I changed:** I filtered the data to include only years from 2000 before applying the rolling average in Pandas. Now both results match, except for a small `0.1` rounding difference.

### **Entry 2: Understanding Big-O Through Real Examples**

- **What I observed:** I searched for 1,000 LEGO set IDs in 18,540 records. Using a Python list took around 200 ms, while using a set took less than 0.1 ms.
- **What I learned:** A set makes searching much faster because it does not need to check every item one by one.
- **My takeaway:** When checking for duplicate IDs or records in a data pipeline, I should use a `set` or `dict` instead of a list.

### **Entry 3: Fixing File-Locking Issues on Windows**

- **What went wrong:** My unit tests failed on Windows with a `PermissionError` when trying to delete the temporary `ingestion.log` file.
- **Why it happened:** The log file was still being used by the logging handler, and the database connection was not fully closed.
- **What I changed:** I closed the logging handlers and disposed of the SQLAlchemy engine inside a `finally` block.
- **What I learned:** It is important to close files and database connections properly, especially when running tests that create temporary files.
