# Week 4: Big Data Concepts (LEGO dataset)

    pip install -r requirements.txt
    python 01_csv_vs_parquet.py              # the real (small) files
    python 01_csv_vs_parquet.py --scale 100  # sets table x100, ~1.8M rows, to see the effect at size

Compares CSV, Parquet (snappy/gzip/zstd) and ORC on size, full read and a 2-column read.
Output in `results/benchmark.csv`. Notes in `notes/`.
Dataset: LEGO sets, minifigures and themes 1975-2025 (Rebrickable data).

## Reading the results honestly

- The real files are tiny, so on `lego_themes` (464 rows) Parquet barely helps and can even be slower.
  Columnar formats pay off with size.
- `--scale` repeats identical rows, so compression looks better than real data would (8-9% of CSV).
  Treat the scaled run as a demo of the trend, not as a real-world ratio.
- pyarrow's ORC writer is uncompressed unless `compression` is set; the script sets snappy.
