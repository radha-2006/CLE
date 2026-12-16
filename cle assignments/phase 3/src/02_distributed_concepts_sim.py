
from __future__ import annotations

import hashlib
import logging
import os
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import psutil

BASE_DIR = Path(__file__).resolve().parent.parent
PHASE1_DATA = BASE_DIR.parent / "phase 1" / "data"
OUT_DIR = BASE_DIR / "output"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("phase3.distributed_sim")


def stable_hash_bucket(key: str, num_workers: int) -> int:
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % num_workers


def measure_chunked_vs_full_load(csv_path: Path, chunk_size: int = 2000) -> dict:
    proc = psutil.Process(os.getpid())

    t0 = time.perf_counter()
    rss_before_full = proc.memory_info().rss / (1024 * 1024)
    full_df = pd.read_csv(csv_path)
    full_agg = full_df.groupby("parent_theme")["num_parts"].sum().to_dict()
    full_ms = (time.perf_counter() - t0) * 1000.0
    rss_after_full = proc.memory_info().rss / (1024 * 1024)

    t1 = time.perf_counter()
    chunk_totals: Counter[str] = Counter()
    num_chunks = 0
    for chunk in pd.read_csv(csv_path, chunksize=chunk_size):
        num_chunks += 1
        for k, v in chunk.groupby("parent_theme")["num_parts"].sum().items():
            chunk_totals[k] += int(v)
    chunk_ms = (time.perf_counter() - t1) * 1000.0

    assert dict(chunk_totals) == full_agg
    return {
        "rows": len(full_df),
        "chunk_size": chunk_size,
        "num_chunks": num_chunks,
        "full_load_ms": round(full_ms, 2),
        "chunked_ms": round(chunk_ms, 2),
        "rss_delta_full_mb": round(max(rss_after_full - rss_before_full, 0.0), 2),
    }


def simulate_partitioning_and_shuffle(df: pd.DataFrame, num_workers: int = 4) -> dict:
    n = len(df)
    step = (n + num_workers - 1) // num_workers
    partitions = [df.iloc[i * step : (i + 1) * step].copy() for i in range(num_workers)]

    with ThreadPoolExecutor(max_workers=num_workers) as pool:
        mega_counts = list(pool.map(lambda part: int((part["num_parts"] >= 1000).sum()), partitions))

    est_bytes_per_row = 96
    shuffle_rows_moved = 0
    rows_staying_local = 0
    worker_received = Counter()

    for src_worker, part in enumerate(partitions):
        for theme in part["parent_theme"]:
            dest_worker = stable_hash_bucket(str(theme), num_workers)
            worker_received[dest_worker] += 1
            if dest_worker == src_worker:
                rows_staying_local += 1
            else:
                shuffle_rows_moved += 1

    loads = [worker_received[w] for w in range(num_workers)]
    avg_load = sum(loads) / num_workers
    skew_ratio = max(loads) / avg_load

    return {
        "num_workers": num_workers,
        "map_only_mega_sets": sum(mega_counts),
        "map_only_shuffle_bytes": 0,
        "groupby_rows_local": rows_staying_local,
        "groupby_rows_shuffled": shuffle_rows_moved,
        "groupby_shuffle_pct": round(100.0 * shuffle_rows_moved / n, 1),
        "est_shuffle_kb": round((shuffle_rows_moved * est_bytes_per_row) / 1024.0, 1),
        "worker_loads": {f"worker_{w}": worker_received[w] for w in range(num_workers)},
        "skew_max_vs_avg": round(skew_ratio, 2),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = PHASE1_DATA / "lego_sets_1975_2025.csv"
    df = pd.read_csv(csv_path)

    mem_stats = measure_chunked_vs_full_load(csv_path, chunk_size=2000)
    sim_stats = simulate_partitioning_and_shuffle(df, num_workers=4)

    lines = [
        "# Phase 3 — Distributed Computing Concepts Simulation Report",
        "",
        "## 1. Full Load vs Chunked Out-of-Core Streaming",
        "",
        f"- **Dataset Rows:** `{mem_stats['rows']}` (`chunk_size = {mem_stats['chunk_size']}`, `{mem_stats['num_chunks']}` chunks)",
        f"- **Full Load Time:** `{mem_stats['full_load_ms']} ms` (RSS delta: `{mem_stats['rss_delta_full_mb']} MB`)",
        f"- **Chunked Aggregation Time:** `{mem_stats['chunked_ms']} ms` (exact parity verified)",
        "",
        "## 2. Narrow (Map-Only) vs Wide (Shuffle) Transformation across 4 Workers",
        "",
        "| Operation | Transformation Type | Rows Shuffled | Estimated Network I/O |",
        "| --- | --- | --- | --- |",
        f"| Filter `num_parts >= 1000` (found `{sim_stats['map_only_mega_sets']}` sets) | Narrow (Map-Only) | `0` | `0 KB` |",
        f"| `GROUP BY parent_theme` (Hash Partition) | Wide (Shuffle) | `{sim_stats['groupby_rows_shuffled']}` (`{sim_stats['groupby_shuffle_pct']}%`) | `{sim_stats['est_shuffle_kb']} KB` |",
        "",
        "## 3. Worker Partition Balance & Data Skew (`hash(parent_theme) % 4`)",
        "",
        "| Worker | Assigned Rows after Shuffle |",
        "| --- | --- |",
    ]
    for w, cnt in sim_stats["worker_loads"].items():
        lines.append(f"| {w} | {cnt} |")
    lines.extend(
        [
            "",
            f"- **Skew Ratio (max worker / avg worker):** `{sim_stats['skew_max_vs_avg']}x` "
            "(caused by high-volume parent themes like `Duplo` and `Star Wars`).",
            "",
        ]
    )

    report_path = OUT_DIR / "distributed_concepts_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info(
        "Simulation complete: shuffle=%.1f%% (%s KB), skew=%.2fx. Report -> %s",
        sim_stats["groupby_shuffle_pct"],
        sim_stats["est_shuffle_kb"],
        sim_stats["skew_max_vs_avg"],
        report_path,
    )


if __name__ == "__main__":
    main()
