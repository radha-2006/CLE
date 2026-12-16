
from __future__ import annotations

import logging
import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.orc as orc
import pyarrow.parquet as pq

try:
    import tzdata

    os.environ.setdefault("TZDIR", str(Path(tzdata.__file__).resolve().parent / "zoneinfo"))
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
PHASE1_DATA = BASE_DIR.parent / "phase 1" / "data"
PHASE2_OUT = BASE_DIR.parent / "phase 2" / "output"
OUT_DIR = BASE_DIR / "output"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("phase3.format_benchmark")


def time_fn(fn: Callable[[], object], repeats: int = 3) -> float:
    timings = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        timings.append((time.perf_counter() - t0) * 1000.0)
    return round(float(np.median(timings)), 2)


def convert_phase2_csvs() -> list[dict]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("Phase 2 API Posts (100 rows)", PHASE2_OUT / "api_posts_cleaned.csv", "api_posts_cleaned"),
        ("Phase 2 Minifigs (15,790 rows)", PHASE2_OUT / "lego_minifigs_enriched.csv", "lego_minifigs_enriched"),
        ("Phase 1 LEGO Sets (18,540 rows)", PHASE1_DATA / "lego_sets_1975_2025.csv", "lego_sets_1975_2025"),
    ]
    rows = []
    for label, csv_path, stem in targets:
        if not csv_path.exists():
            raise FileNotFoundError(f"Missing expected input CSV: {csv_path}")

        df = pd.read_csv(csv_path)
        pq_path = OUT_DIR / f"{stem}.parquet"
        orc_path = OUT_DIR / f"{stem}.orc"

        df.to_parquet(pq_path, engine="pyarrow", compression="snappy", index=False)
        orc.write_table(pa.Table.from_pandas(df, preserve_index=False), orc_path)

        csv_kb = csv_path.stat().st_size / 1024.0
        pq_kb = pq_path.stat().st_size / 1024.0
        orc_kb = orc_path.stat().st_size / 1024.0

        csv_ms = time_fn(lambda p=csv_path: pd.read_csv(p))
        pq_ms = time_fn(lambda p=pq_path: pd.read_parquet(p, engine="pyarrow"))
        orc_ms = time_fn(lambda p=orc_path: orc.read_table(p).to_pandas())

        rows.append(
            {
                "dataset": label,
                "csv_kb": round(csv_kb, 1),
                "parquet_kb": round(pq_kb, 1),
                "orc_kb": round(orc_kb, 1),
                "pq_ratio": round(csv_kb / max(pq_kb, 0.01), 2),
                "csv_read_ms": csv_ms,
                "parquet_read_ms": pq_ms,
                "orc_read_ms": orc_ms,
            }
        )
        logger.info(
            "Converted %-32s | CSV=%.1f KB (%.2f ms) | Parquet=%.1f KB (%.2f ms) | ORC=%.1f KB (%.2f ms)",
            label, csv_kb, csv_ms, pq_kb, pq_ms, orc_kb, orc_ms,
        )
    return rows


def run_scaled_format_benchmark(scale_factor: int = 20) -> tuple[list[dict], list[dict]]:
    base_df = pd.read_csv(PHASE1_DATA / "lego_sets_1975_2025.csv")
    scaled_df = pd.concat([base_df] * scale_factor, ignore_index=True)
    scaled_df["replica_id"] = np.repeat(np.arange(scale_factor), len(base_df))
    scaled_df["set_num"] = scaled_df["set_num"] + "-r" + scaled_df["replica_id"].astype(str)
    total_rows = len(scaled_df)
    logger.info("Running scaled format benchmark on %d rows (%dx LEGO sets)...", total_rows, scale_factor)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        csv_path = tmp_dir / "scaled_sets.csv"
        scaled_df.to_csv(csv_path, index=False)
        csv_mb = csv_path.stat().st_size / (1024.0 * 1024.0)
        csv_full_ms = time_fn(lambda: pd.read_csv(csv_path))
        csv_2col_ms = time_fn(lambda: pd.read_csv(csv_path, usecols=["set_num", "num_parts"]))

        table = pa.Table.from_pandas(scaled_df, preserve_index=False)

        format_rows = [
            {
                "format": "CSV (text, row-based)",
                "size_mb": round(csv_mb, 2),
                "vs_csv_ratio": "1.00x",
                "full_read_ms": csv_full_ms,
                "two_col_read_ms": csv_2col_ms,
            }
        ]

        for codec in ("none", "snappy", "gzip", "zstd"):
            pq_path = tmp_dir / f"scaled_{codec}.parquet"
            pq.write_table(table, pq_path, compression=codec, row_group_size=100_000)
            size_mb = pq_path.stat().st_size / (1024.0 * 1024.0)
            full_ms = time_fn(lambda p=pq_path: pd.read_parquet(p, engine="pyarrow"))
            col2_ms = time_fn(lambda p=pq_path: pd.read_parquet(p, engine="pyarrow", columns=["set_num", "num_parts"]))
            format_rows.append(
                {
                    "format": f"Parquet ({codec})",
                    "size_mb": round(size_mb, 2),
                    "vs_csv_ratio": f"{round(csv_mb / size_mb, 2)}x smaller",
                    "full_read_ms": full_ms,
                    "two_col_read_ms": col2_ms,
                }
            )

        orc_path = tmp_dir / "scaled.orc"
        orc.write_table(table, orc_path)
        orc_mb = orc_path.stat().st_size / (1024.0 * 1024.0)
        orc_full_ms = time_fn(lambda: orc.read_table(orc_path).to_pandas())
        orc_2col_ms = time_fn(lambda: orc.read_table(orc_path, columns=["set_num", "num_parts"]).to_pandas())
        format_rows.append(
            {
                "format": "ORC (columnar)",
                "size_mb": round(orc_mb, 2),
                "vs_csv_ratio": f"{round(csv_mb / orc_mb, 2)}x smaller",
                "full_read_ms": orc_full_ms,
                "two_col_read_ms": orc_2col_ms,
            }
        )

        snappy_path = tmp_dir / "scaled_snappy.parquet"
        pushdown_rows = [
            {
                "query": "CSV full scan + pandas filter (year >= 2020, 2 cols)",
                "read_ms": time_fn(
                    lambda: pd.read_csv(csv_path).loc[lambda d: d["year"] >= 2020, ["set_num", "num_parts"]]
                ),
            },
            {
                "query": "Parquet Snappy predicate pushdown + column projection",
                "read_ms": time_fn(
                    lambda: pd.read_parquet(
                        snappy_path,
                        engine="pyarrow",
                        columns=["set_num", "num_parts"],
                        filters=[("year", ">=", 2020)],
                    )
                ),
            },
        ]

    return format_rows, pushdown_rows


def demo_partitioning_and_schema_evolution() -> dict:
    part_dir = OUT_DIR / "lego_sets_partitioned_parquet"
    if part_dir.exists():
        shutil.rmtree(part_dir)

    df = pd.read_csv(PHASE1_DATA / "lego_sets_1975_2025.csv")
    df["decade"] = (df["year"] // 10) * 10

    pq.write_to_dataset(
        pa.Table.from_pandas(df, preserve_index=False),
        root_path=str(part_dir),
        partition_cols=["decade"],
        existing_data_behavior="overwrite_or_ignore",
    )

    evolved_batch = pd.DataFrame(
        [
            {
                "set_num": "99999-1",
                "name": "Future Lakehouse Headquarters",
                "year": 2026,
                "theme_name": "Icons",
                "parent_theme": "Icons",
                "num_parts": 4200,
                "num_minifigs": 8,
                "num_unique_colors": 32,
                "has_minifigs": True,
                "img_url": "https://example.com/99999-1.jpg",
                "designer_note": "Schema evolution demo row",
                "decade": 2020,
            }
        ]
    )
    pq.write_to_dataset(
        pa.Table.from_pandas(evolved_batch, preserve_index=False),
        root_path=str(part_dir),
        partition_cols=["decade"],
        existing_data_behavior="overwrite_or_ignore",
    )

    file_schemas = [pq.read_schema(p) for p in sorted(part_dir.rglob("*.parquet"))]
    unified_schema = pa.unify_schemas(file_schemas).append(pa.field("decade", pa.int32()))
    dataset = ds.dataset(part_dir, format="parquet", partitioning="hive", schema=unified_schema)
    pruned_2020 = dataset.to_table(
        columns=["set_num", "year", "num_parts", "designer_note"],
        filter=ds.field("decade") == 2020,
    ).to_pandas()

    non_null_notes = int(pruned_2020["designer_note"].notna().sum())
    null_notes = int(pruned_2020["designer_note"].isna().sum())
    partitions = sorted(p.name for p in part_dir.iterdir() if p.is_dir())

    logger.info(
        "Partitioned + Evolved Parquet: %s | 2020s partition rows=%d (designer_note non-null=%d, null=%d)",
        partitions, len(pruned_2020), non_null_notes, null_notes,
    )
    return {
        "partitions": partitions,
        "partition_2020_rows": len(pruned_2020),
        "evolved_col_non_null": non_null_notes,
        "evolved_col_null_backfilled": null_notes,
    }


def write_report(
    converted: list[dict],
    format_rows: list[dict],
    pushdown_rows: list[dict],
    evo_info: dict,
) -> Path:
    lines = [
        "# Phase 3 — CSV vs Parquet vs ORC Benchmark Report",
        "",
        "## 1. Phase 1 & Phase 2 CSV -> Parquet / ORC Conversions",
        "",
        "| Dataset | CSV (KB) | Parquet Snappy (KB) | ORC (KB) | Parquet Compression | CSV Read (ms) | Parquet Read (ms) | ORC Read (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in converted:
        lines.append(
            f"| {r['dataset']} | {r['csv_kb']} | {r['parquet_kb']} | {r['orc_kb']} | "
            f"{r['pq_ratio']}x | {r['csv_read_ms']} | {r['parquet_read_ms']} | {r['orc_read_ms']} |"
        )

    lines.extend(
        [
            "",
            "## 2. Scaled Benchmark (370,800 Rows = 20x LEGO Sets): Codecs & Column Projection",
            "",
            "| Format | File Size (MB) | Size vs CSV | Full Read (ms) | 2-Column Read (ms) |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for r in format_rows:
        lines.append(
            f"| {r['format']} | {r['size_mb']} | {r['vs_csv_ratio']} | {r['full_read_ms']} | {r['two_col_read_ms']} |"
        )

    lines.extend(
        [
            "",
            "## 3. Predicate Pushdown + Column Projection (`year >= 2020`, 2 columns)",
            "",
            "| Strategy | Read Time (ms) |",
            "| --- | --- |",
        ]
    )
    for r in pushdown_rows:
        lines.append(f"| {r['query']} | {r['read_ms']} |")

    lines.extend(
        [
            "",
            "## 4. Hive Partitioning & Schema Evolution Verification",
            "",
            f"- **Partitions Created:** `{', '.join(evo_info['partitions'])}`",
            f"- **2020s Partition Rows Read:** `{evo_info['partition_2020_rows']}`",
            f"- **Evolved Column (`designer_note`)**: `{evo_info['evolved_col_non_null']}` new row populated, "
            f"`{evo_info['evolved_col_null_backfilled']}` historical rows safely read as `NULL`.",
            "",
        ]
    )

    report_path = OUT_DIR / "format_benchmark_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Saved benchmark report -> %s", report_path)
    return report_path


def main() -> None:
    converted = convert_phase2_csvs()
    format_rows, pushdown_rows = run_scaled_format_benchmark(scale_factor=20)
    evo_info = demo_partitioning_and_schema_evolution()
    write_report(converted, format_rows, pushdown_rows, evo_info)


if __name__ == "__main__":
    main()
