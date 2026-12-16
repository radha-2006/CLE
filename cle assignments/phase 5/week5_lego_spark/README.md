# Week 5: Apache Spark Core (LEGO dataset)

    pip install -r requirements.txt          # needs Java 8/11/17
    python 00_make_parquet.py                # Phase 3 output, CSV -> Parquet
    python 01_basics.py                      # activity 2
    python 02_groupby_ui.py --hold 300       # activity 3, open http://localhost:4040
    python 03_shuffle_and_cache.py           # narrow/wide, cache, repartition/coalesce
    python 04_pandas_check.py                # Spark result == pandas result

Databricks Community Edition: upload the two parquet files, drop `get_spark()` (a `spark` session already exists).
