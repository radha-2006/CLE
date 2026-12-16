# Phase 2 (Week 2–3): Python for Data Engineering

This folder contains the **Phase 2 Python for Data Engineering** assignment built on top of the Phase 1 LEGO Catalog dataset (`phase 1/`) plus live public REST API pipelines (`JSONPlaceholder` and `Open-Meteo`).

---

## Folder Structure

```text
phase 2/
├── README.md                                  # Setup, roadmap checklist & usage guide
├── learning_journal.md                        # Phase 2 engineering journal
├── requirements.txt                           # Python dependencies (pip / venv)
├── src/
│   ├── 01_python_core_and_oop.py              # Core Python, Big-O, OOP, NumPy, JSON/Parquet, SQLAlchemy
│   ├── 02_sql_to_pandas_parity.py             # Hands-On #1: 5 Phase 1 SQL queries rebuilt in pandas
│   ├── 03_rest_api_to_parquet_cli.py          # Hands-On #2 & #4: Public REST API -> pandas -> CSV/Parquet CLI
│   └── 04_mini_project_ingestion.py           # Mini-Project: Scheduled API ingestion -> SQLite + logging
├── tests/
│   └── test_phase2.py                         # Unit tests (OOP, SQL-vs-pandas parity, CLI, DB upsert)
├── data/
│   └── ingested_weather.db                    # SQLite target populated by 04_mini_project_ingestion.py
├── logs/
│   └── ingestion.log                          # Structured rotating log from ingestion mini-project
└── output/
    ├── core_oop_summary.json                  # Summary + Big-O benchmark JSON
    ├── lego_sets_enriched.parquet             # Enriched LEGO sets (Parquet / PyArrow)
    ├── lego_minifigs_enriched.csv             # Enriched minifigures CSV
    ├── sql_vs_pandas_comparison.md            # Verified SQL vs pandas parity report
    ├── api_posts_cleaned.csv                  # Cleaned REST API posts CSV
    └── api_posts_cleaned.parquet              # Cleaned REST API posts Parquet
```

---

## Roadmap Coverage Checklist

- [x] **Core Topics**:
  - Fundamentals (`types`, `control flow`, `functions`, `comprehensions`, `custom exceptions`)
  - Data structures (`list`, `dict`, `set`, `tuple` + empirical Big-O `O(N)` vs `O(1)` lookup benchmark)
  - OOP (`BaseCatalogPipeline` ABC + `LegoSetPipeline` / `MinifigPipeline` inheritance + `@dataclass`)
  - File handling (`csv`, `json`, `Parquet` via `pyarrow`)
  - `pandas` (`merge`, `groupby`, `agg`, `pivot_table`, null handling, `rolling`, `shift`, `pd.cut`)
  - `numpy` (`np.log1p`, z-scores, `np.where`, `np.select` vectorization)
  - `requests` (HTTP `Session` + exponential backoff `Retry` + timeouts)
  - `logging` (console + `RotatingFileHandler`, replacing `print` statements)
  - `sqlalchemy` (SQLite querying & idempotent `ON CONFLICT` upserts)
  - Packaging (`requirements.txt` + `venv` setup instructions below)
- [x] **Hands-On #1**: 5 Phase 1 SQL queries rebuilt in `pandas` and verified against `phase 1/lego_1975_2025.db` (`src/02_sql_to_pandas_parity.py`).
- [x] **Hands-On #2 & #4**: `argparse` CLI pulling JSON from JSONPlaceholder REST API (or local `--input-json`), cleaning with `pandas`, and exporting CSV + Parquet (`src/03_rest_api_to_parquet_cli.py`).
- [x] **Mini-Project**: Scheduled Open-Meteo weather API ingestion script cleaning/transforming with `pandas` and idempotently landing into SQLite with logging and error handling (`src/04_mini_project_ingestion.py`).
- [ ] **Hands-On #3 (Self-Paced)**: Practice 30 Easy–Medium Python problems on HackerRank / LeetCode (strings, lists, dictionaries).

---

## Virtual Environment & How to Run

```powershell
cd "c:\Users\radha\Downloads\cle assignments\phase 2"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run scripts
python src\01_python_core_and_oop.py
python src\02_sql_to_pandas_parity.py
python src\03_rest_api_to_parquet_cli.py --output-csv output\api_posts_cleaned.csv --output-parquet output\api_posts_cleaned.parquet
python src\04_mini_project_ingestion.py --max-runs 1

# Run unit tests
python -m unittest discover -s tests -v
```
