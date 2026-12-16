

from __future__ import annotations

import csv
import json
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parent.parent
PHASE1_DATA_DIR = BASE_DIR.parent / "phase 1" / "data"
PHASE1_DB_PATH = BASE_DIR.parent / "phase 1" / "lego_1975_2025.db"
OUTPUT_DIR = BASE_DIR / "output"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("phase2.core_oop")


class PipelineDataError(Exception):
    """Raised when input files or schema expectations fail validation."""


@dataclass(frozen=True)
class SetRecord:
    """Immutable value object representing a single LEGO set (tuple-like, hashable)."""

    set_num: str
    name: str
    year: int
    theme_name: str
    parent_theme: str
    num_parts: int
    num_minifigs: int
    num_unique_colors: int
    has_minifigs: bool



class BaseCatalogPipeline(ABC):
    """Abstract base class defining an Extract -> Transform -> Load/Report lifecycle."""

    def __init__(self, source_csv: Path) -> None:
        if not source_csv.exists():
            raise PipelineDataError(f"Missing required CSV file: {source_csv}")
        self.source_csv = source_csv
        self._records: list[dict[str, str]] = []

    def extract(self) -> list[dict[str, str]]:
        """Read raw CSV rows using standard-library csv.DictReader."""
        with self.source_csv.open("r", encoding="utf-8", newline="") as f:
            self._records = list(csv.DictReader(f))
        logger.info("Extracted %d rows from %s", len(self._records), self.source_csv.name)
        return self._records

    @abstractmethod
    def transform(self) -> pd.DataFrame:
        """Transform raw records into a typed, cleaned DataFrame."""

    def run(self) -> pd.DataFrame:
        self.extract()
        return self.transform()


class LegoSetPipeline(BaseCatalogPipeline):
    """Concrete pipeline for LEGO sets with NumPy vectorization & file exports."""

    def transform(self) -> pd.DataFrame:
        if not self._records:
            raise PipelineDataError("Cannot transform empty record set; call extract() first.")

        df = pd.DataFrame(self._records)
        for col in ("year", "num_parts", "num_minifigs", "num_unique_colors"):
            df[col] = pd.to_numeric(df[col], errors="raise").astype(np.int64)
        df["has_minifigs"] = df["has_minifigs"].map({"True": True, "False": False})
        if df["has_minifigs"].isna().any():
            raise PipelineDataError("Unexpected non-boolean value in has_minifigs.")

        parts_arr = df["num_parts"].to_numpy(dtype=np.float64)
        colors_arr = df["num_unique_colors"].to_numpy(dtype=np.float64)

        df["log1p_parts"] = np.round(np.log1p(parts_arr), 4)
        df["parts_zscore"] = np.round(
            (parts_arr - np.mean(parts_arr)) / np.std(parts_arr), 4
        )
        df["parts_per_color"] = np.where(
            colors_arr > 0, np.round(parts_arr / np.maximum(colors_arr, 1.0), 2), np.nan
        )

        
        conditions = [
            parts_arr < 50,
            parts_arr < 250,
            parts_arr < 1000,
        ]
        choices = ["Micro (<50)", "Small (50-249)", "Medium (250-999)"]
        df["size_tier"] = np.select(conditions, choices, default="Large (1000+)")

        logger.info("Transformed %d LEGO sets with NumPy vectorized metrics.", len(df))
        return df


class MinifigPipeline(BaseCatalogPipeline):
    """Concrete pipeline for LEGO minifigures."""

    def transform(self) -> pd.DataFrame:
        df = pd.DataFrame(self._records)
        df["num_parts"] = pd.to_numeric(df["num_parts"], errors="raise").astype(np.int64)
        df["total_sets_appeared"] = pd.to_numeric(
            df["total_sets_appeared"], errors="raise"
        ).astype(np.int64)
        df["is_exclusive"] = df["total_sets_appeared"] == 1
        logger.info("Transformed %d minifigures.", len(df))
        return df



def demonstrate_data_structures_and_big_o(sets_df: pd.DataFrame) -> dict[str, Any]:
    """
    Show list, dict, set, tuple, comprehensions, and empirically measure O(n)
    list membership vs O(1) hash-set membership lookup.
    """
    tier_order: tuple[str, ...] = (
        "Micro (<50)",
        "Small (50-249)",
        "Medium (250-999)",
        "Large (1000+)",
    )

    all_set_nums_list: list[str] = [s for s in sets_df["set_num"]]
    all_set_nums_set: set[str] = set(all_set_nums_list)

    mega_counts_by_theme: dict[str, int] = {
        theme: int(cnt)
        for theme, cnt in (
            sets_df.loc[sets_df["num_parts"] >= 1000]
            .groupby("parent_theme")["set_num"]
            .count()
            .items()
        )
    }

    probe_targets = all_set_nums_list[-500:] + ["NONEXISTENT-9999"] * 500

    t0 = time.perf_counter()
    list_hits = sum(1 for target in probe_targets if target in all_set_nums_list)
    list_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    set_hits = sum(1 for target in probe_targets if target in all_set_nums_set)
    set_ms = (time.perf_counter() - t1) * 1000.0

    assert list_hits == set_hits == 500
    speedup = list_ms / max(set_ms, 1e-6)

    top_row = sets_df.sort_values("num_parts", ascending=False).iloc[0]
    top_record = SetRecord(
        set_num=str(top_row["set_num"]),
        name=str(top_row["name"]),
        year=int(top_row["year"]),
        theme_name=str(top_row["theme_name"]),
        parent_theme=str(top_row["parent_theme"]),
        num_parts=int(top_row["num_parts"]),
        num_minifigs=int(top_row["num_minifigs"]),
        num_unique_colors=int(top_row["num_unique_colors"]),
        has_minifigs=bool(top_row["has_minifigs"]),
    )

    summary = {
        "tier_order": list(tier_order),
        "total_sets": len(all_set_nums_list),
        "unique_parent_themes_with_mega_sets": len(mega_counts_by_theme),
        "top_mega_theme": max(mega_counts_by_theme, key=mega_counts_by_theme.get),
        "top_set_record": top_record.__dict__,
        "big_o_benchmark": {
            "probes": len(probe_targets),
            "list_lookup_ms": round(list_ms, 3),
            "set_lookup_ms": round(set_ms, 3),
            "set_speedup_x": round(speedup, 1),
        },
    }
    logger.info(
        "Big-O lookup benchmark (1,000 probes): list=%.2f ms vs set=%.3f ms (%.1fx faster)",
        list_ms,
        set_ms,
        speedup,
    )
    return summary



def export_artifacts_and_query_db(
    sets_df: pd.DataFrame, minifigs_df: pd.DataFrame, summary: dict[str, Any]
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_path = OUTPUT_DIR / "core_oop_summary.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    loaded_summary = json.loads(json_path.read_text(encoding="utf-8"))
    assert loaded_summary["total_sets"] == len(sets_df)

    parquet_path = OUTPUT_DIR / "lego_sets_enriched.parquet"
    sets_df.to_parquet(parquet_path, engine="pyarrow", index=False)
    parquet_check = pd.read_parquet(parquet_path, engine="pyarrow")
    assert len(parquet_check) == len(sets_df)

    csv_path = OUTPUT_DIR / "lego_minifigs_enriched.csv"
    minifigs_df.to_csv(csv_path, index=False)

    if PHASE1_DB_PATH.exists():
        engine = create_engine(f"sqlite:///{PHASE1_DB_PATH}")
        with engine.connect() as conn:
            result = conn.execute(
                text(
                    """
                    SELECT dy.era_label, COUNT(*) AS sets_count, ROUND(AVG(fs.num_parts), 1) AS avg_parts
                    FROM fact_sets fs
                    JOIN dim_year dy ON dy.year_id = fs.year_id
                    GROUP BY dy.era_label
                    ORDER BY MIN(dy.year_id)
                    """
                )
            ).fetchall()
        logger.info("SQLAlchemy verified %d era rows from Phase 1 DB.", len(result))
    else:
        logger.warning("Phase 1 DB not found at %s; skipping SQLAlchemy read.", PHASE1_DB_PATH)

    logger.info(
        "Wrote JSON (%s), Parquet (%s, %.1f KB), and CSV (%s).",
        json_path.name,
        parquet_path.name,
        parquet_path.stat().st_size / 1024.0,
        csv_path.name,
    )


def main() -> None:
    sets_df = LegoSetPipeline(PHASE1_DATA_DIR / "lego_sets_1975_2025.csv").run()
    minifigs_df = MinifigPipeline(PHASE1_DATA_DIR / "lego_minifigures_1975_2025.csv").run()
    summary = demonstrate_data_structures_and_big_o(sets_df)
    export_artifacts_and_query_db(sets_df, minifigs_df, summary)


if __name__ == "__main__":
    main()
