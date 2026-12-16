
import argparse
import time
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.orc as orc
import pyarrow.parquet as pq

parser = argparse.ArgumentParser()
parser.add_argument("--scale", type=int, default=1, help="repeat the sets table N times")
parser.add_argument("--repeat", type=int, default=5, help="reads per format, best time kept")
args = parser.parse_args()

DATA = Path("data")
Path("results").mkdir(exist_ok=True)


def best_time(fn):
    out = []
    for _ in range(args.repeat):
        t = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t)
    return min(out)


def benchmark(name, csv_path, cols):
    df = pd.read_csv(csv_path)
    table = pa.Table.from_pandas(df, preserve_index=False)
    files = {"csv": csv_path}
    for codec in ["snappy", "gzip", "zstd"]:
        p = csv_path.with_name(f"{csv_path.stem}_{codec}.parquet")
        pq.write_table(table, p, compression=codec)
        files[f"parquet_{codec}"] = p
    o = csv_path.with_suffix(".orc")
    orc.write_table(table, o, compression="snappy")
    files["orc"] = o

    def reader(fmt, path, columns=None):
        if fmt == "csv":
            return lambda: pd.read_csv(path, usecols=columns)
        if fmt == "orc":
            return lambda: orc.read_table(path, columns=columns).to_pandas()
        return lambda: pd.read_parquet(path, columns=columns)

    base = csv_path.stat().st_size
    rows = []
    for fmt, path in files.items():
        rows.append({
            "dataset": name, "rows": len(df), "format": fmt,
            "size_mb": round(path.stat().st_size / 1e6, 2),
            "vs_csv": f"{path.stat().st_size / base:.0%}",
            "read_all_ms": round(best_time(reader(fmt, path)) * 1000, 1),
            "read_cols_ms": round(best_time(reader(fmt, path, cols)) * 1000, 1),
        })
    return rows


results = []
for name, cols in [("lego_sets", ["year", "num_parts"]),
                   ("lego_minifigures", ["num_parts", "total_sets_appeared"]),
                   ("lego_themes", ["theme_name", "total_sets"])]:
    results += benchmark(name, DATA / f"{name}_1975_2025.csv", cols)

if args.scale > 1:
    big = pd.concat([pd.read_csv(DATA / "lego_sets_1975_2025.csv")] * args.scale, ignore_index=True)
    big_path = DATA / "scaled_sets.csv"
    big.to_csv(big_path, index=False)
    results += benchmark(f"lego_sets_x{args.scale}", big_path, ["year", "num_parts"])

out = pd.DataFrame(results)
print(out.to_string(index=False))
out.to_csv("results/benchmark.csv", index=False)

print("\nschema Parquet kept (CSV had to guess these):")
print(pq.read_schema(DATA / "lego_sets_1975_2025_snappy.parquet").to_string().split("-- schema")[0])
