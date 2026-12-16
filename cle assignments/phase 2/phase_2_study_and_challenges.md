# Phase 2: What I Studied & Challenges I Faced

**Topic:** Python for Data Engineering (Weeks 2–3)  
**Datasets & APIs Used:** Phase 1 LEGO Catalog (18,540 sets and 15,790 minifigures), JSONPlaceholder and Open-Meteo APIs.

---

## 1. What Topics I Studied

- **Python Basics and Data Structures:** Learned how to work with lists, dictionaries, sets and tuples. Practiced writing functions, using loops, comprehensions and handling errors with `try/except`. Also understood why sets and dictionaries are faster than lists for searching.

- **Object-Oriented Programming (OOP):** Learned how to create classes and reuse code through inheritance. Built a base class called `BaseCatalogPipeline` and used it in `LegoSetPipeline` and `MinifigPipeline`. Also learned to use `@dataclass`.

- **Working with Files:** Practiced reading and writing CSV and JSON files and saving data in Parquet format using `pyarrow`.

- **Pandas and NumPy:** Used pandas for cleaning and analyzing data. Practiced operations like `merge`, `groupby`, `pivot_table`, handling missing values, `shift()` and `rolling()`. Used NumPy for faster calculations instead of writing loops for every row.

- **REST APIs and Python Tools:** Learned how to fetch data from APIs using `requests`, handle network errors, and use retries and timeouts. Also worked with `argparse` to run Python scripts from the command line and `logging` to record errors and execution details.

- **Database Connectivity and Testing:** Connected Python to SQLite using SQLAlchemy, performed database upserts, created a virtual environment, managed packages using `requirements.txt` and wrote unit tests using `unittest`.

---

## 2. What I Built

1. **`src/01_python_core_and_oop.py`** – Practiced OOP, NumPy calculations, data structure performance testing, JSON and Parquet exports, and database connectivity.

2. **`src/02_sql_to_pandas_parity.py`** – Recreated 5 SQL queries from Phase 1 using pandas and compared the results with SQLite to check whether they matched.

3. **`src/03_rest_api_to_parquet_cli.py`** – Built a command-line script to fetch data from JSONPlaceholder, clean it using pandas, and save it in CSV and Parquet formats.

4. **`src/04_mini_project_ingestion.py`** – Built a small weather data pipeline using the Open-Meteo API. It fetches weather forecasts, cleans the data and stores it in an SQLite database. Added logging to track successful runs and errors.

5. **`tests/test_phase2.py`** – Created unit tests to check the project functionality. All 4 tests passed.

---

## 3. Challenges I Faced & How I Fixed Them

### Challenge 1: Difference Between SQL and Pandas Moving Averages

- **Problem:** While comparing the 5-year moving average in SQL and pandas, I noticed a difference of 16.0 for the year 2000.
- **Reason and Solution:** SQL was filtering the years from 2000 before calculating the moving average, whereas pandas was calculating it using all the years from 1975 first. I changed the pandas code to filter the data before applying `rolling(5)`. After that, the results matched, with only a small 0.1 rounding difference in Q4.

### Challenge 2: Error While Exporting Markdown Reports

- **Problem:** I got an error while using `df.to_markdown()` because the `tabulate` package was not installed.
- **Solution:** Instead of installing another package, I wrote a small function called `df_to_markdown()` to generate the report.

### Challenge 3: File Lock Error During Unit Testing

- **Problem:** My tests failed on Windows with a `PermissionError` because the log file and database were still being used when the temporary folder was being deleted.
- **Solution:** I closed the logging handlers and disposed of the SQLAlchemy engine inside a `finally` block. This released the files properly and fixed the issue.

### Challenge 4: Difference in Search Speed Between Lists and Sets

- **Problem:** I wanted to check how quickly lists and sets could search for LEGO IDs.
- **Observation:** Searching for 1,000 IDs among 18,540 LEGO sets took 221.09 ms using a list, but only 0.072 ms using a set.
- **Learning:** This helped me understand why sets are better for checking duplicates and searching for IDs in data pipelines.

### Challenge 5: Handling API Failures and Duplicate Records

- **Problem:** API requests failed when there was no internet connection. Also, running the weather pipeline multiple times could insert duplicate records.
- **Solution:** Added request timeouts and automatic retries to handle temporary network failures. I also added error logging to track failed runs and used SQLite `ON CONFLICT DO UPDATE` to update existing records instead of inserting duplicates.

---

## 4. Key Takeaway

This phase helped me understand how Python is used in real data engineering tasks, from collecting data through APIs to cleaning, transforming and storing it in databases. I also learned the importance of handling errors, avoiding duplicate records, writing reusable code and testing pipelines properly.
