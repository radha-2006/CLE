
from __future__ import annotations

import logging
from pathlib import Path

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
logger = logging.getLogger("phase2.sql_pandas_parity")


def load_csv_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the 3 raw LEGO CSVs and normalize types/nulls cleanly."""
    sets_df = pd.read_csv(PHASE1_DATA_DIR / "lego_sets_1975_2025.csv")
    themes_df = pd.read_csv(PHASE1_DATA_DIR / "lego_themes_1975_2025.csv")
    figs_df = pd.read_csv(PHASE1_DATA_DIR / "lego_minifigures_1975_2025.csv")

    sets_df["has_minifigs"] = sets_df["has_minifigs"].astype(bool).astype(int)
    sets_df["era_label"] = np.select(
        [
            sets_df["year"] < 1990,
            sets_df["year"] < 2005,
            sets_df["year"] < 2015,
        ],
        [
            "1975-1989 Classic Era",
            "1990-2004 Expansion Era",
            "2005-2014 Modern Era",
        ],
        default="2015-2025 Contemporary Era",
    )
    sets_df["size_tier"] = np.select(
        [
            sets_df["num_parts"] < 50,
            sets_df["num_parts"] < 250,
            sets_df["num_parts"] < 1000,
        ],
        ["Micro (<50)", "Small (50-249)", "Medium (250-999)"],
        default="Large (1000+)",
    )
    return sets_df, themes_df, figs_df


def query1_sql(engine) -> pd.DataFrame:
    sql = """
    WITH parent_metrics AS (
        SELECT
            dp.parent_theme_name,
            COUNT(DISTINCT dt.theme_id) AS subtheme_count,
            COUNT(fs.set_num) AS total_sets,
            SUM(fs.num_parts) AS total_parts,
            ROUND(AVG(fs.num_parts), 1) AS avg_parts_per_set,
            SUM(fs.num_minifigs) AS total_minifigs,
            ROUND(100.0 * AVG(fs.has_minifigs), 1) AS pct_sets_with_minifigs
        FROM fact_sets fs
        JOIN dim_theme dt ON dt.theme_id = fs.theme_id
        JOIN dim_parent_theme dp ON dp.parent_theme_id = dt.parent_theme_id
        GROUP BY dp.parent_theme_name
    )
    SELECT
        ROW_NUMBER() OVER (ORDER BY total_sets DESC) AS rank_by_sets,
        parent_theme_name,
        subtheme_count,
        total_sets,
        ROUND(100.0 * total_sets / SUM(total_sets) OVER (), 2) AS share_of_sets_pct,
        total_parts,
        ROUND(100.0 * total_parts / SUM(total_parts) OVER (), 2) AS share_of_parts_pct,
        avg_parts_per_set,
        total_minifigs,
        pct_sets_with_minifigs
    FROM parent_metrics
    ORDER BY total_sets DESC
    LIMIT 10;
    """
    return pd.read_sql_query(text(sql), engine)


def query1_pandas(sets_df: pd.DataFrame, themes_df: pd.DataFrame) -> pd.DataFrame:
    dim_theme = (
        themes_df.groupby(["theme_name", "parent_theme"], as_index=False)
        .agg(reported_sets=("total_sets", "sum"))
    )
    dim_theme["theme_key"] = dim_theme["theme_name"] + "||" + dim_theme["parent_theme"]

    merged = sets_df.merge(
        dim_theme[["theme_name", "parent_theme", "theme_key"]],
        on=["theme_name", "parent_theme"],
        how="inner",
    )

    grouped = (
        merged.groupby("parent_theme", as_index=False)
        .agg(
            subtheme_count=("theme_key", "nunique"),
            total_sets=("set_num", "count"),
            total_parts=("num_parts", "sum"),
            avg_parts_per_set=("num_parts", "mean"),
            total_minifigs=("num_minifigs", "sum"),
            pct_sets_with_minifigs=("has_minifigs", "mean"),
        )
    )
    grouped["share_of_sets_pct"] = (100.0 * grouped["total_sets"] / grouped["total_sets"].sum()).round(2)
    grouped["share_of_parts_pct"] = (100.0 * grouped["total_parts"] / grouped["total_parts"].sum()).round(2)
    grouped["avg_parts_per_set"] = grouped["avg_parts_per_set"].round(1)
    grouped["pct_sets_with_minifigs"] = (100.0 * grouped["pct_sets_with_minifigs"]).round(1)

    grouped = grouped.sort_values("total_sets", ascending=False).head(10).reset_index(drop=True)
    grouped.insert(0, "rank_by_sets", np.arange(1, len(grouped) + 1))
    grouped = grouped.rename(columns={"parent_theme": "parent_theme_name"})
    return grouped[
        [
            "rank_by_sets",
            "parent_theme_name",
            "subtheme_count",
            "total_sets",
            "share_of_sets_pct",
            "total_parts",
            "share_of_parts_pct",
            "avg_parts_per_set",
            "total_minifigs",
            "pct_sets_with_minifigs",
        ]
    ]


def query2_sql(engine) -> pd.DataFrame:
    sql = """
    SELECT
        dy.era_label,
        COUNT(*) AS total_sets,
        ROUND(AVG(fs.num_parts), 1) AS avg_parts,
        ROUND(AVG(fs.num_unique_colors), 1) AS avg_unique_colors,
        ROUND(100.0 * AVG(fs.has_minifigs), 1) AS pct_with_minifigs,
        SUM(CASE WHEN fs.size_tier = 'Large (1000+)' THEN 1 ELSE 0 END) AS mega_sets_1000_plus,
        ROUND(100.0 * SUM(CASE WHEN fs.size_tier = 'Large (1000+)' THEN 1 ELSE 0 END) / COUNT(*), 2) AS mega_set_share_pct
    FROM fact_sets fs
    JOIN dim_year dy ON dy.year_id = fs.year_id
    GROUP BY dy.era_label
    ORDER BY MIN(dy.year_id);
    """
    return pd.read_sql_query(text(sql), engine)


def query2_pandas(sets_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = sets_df.copy()
    df["is_mega"] = (df["size_tier"] == "Large (1000+)").astype(int)

    era_df = (
        df.groupby("era_label", as_index=False)
        .agg(
            min_year=("year", "min"),
            total_sets=("set_num", "count"),
            avg_parts=("num_parts", "mean"),
            avg_unique_colors=("num_unique_colors", "mean"),
            pct_with_minifigs=("has_minifigs", "mean"),
            mega_sets_1000_plus=("is_mega", "sum"),
        )
        .sort_values("min_year")
        .drop(columns=["min_year"])
        .reset_index(drop=True)
    )
    era_df["avg_parts"] = era_df["avg_parts"].round(1)
    era_df["avg_unique_colors"] = era_df["avg_unique_colors"].round(1)
    era_df["pct_with_minifigs"] = (100.0 * era_df["pct_with_minifigs"]).round(1)
    era_df["mega_set_share_pct"] = (100.0 * era_df["mega_sets_1000_plus"] / era_df["total_sets"]).round(2)

    era_pivot = pd.pivot_table(
        df,
        index="era_label",
        columns="size_tier",
        values="set_num",
        aggfunc="count",
        fill_value=0,
        margins=True,
        margins_name="Total",
    )
    tier_cols = [c for c in ["Micro (<50)", "Small (50-249)", "Medium (250-999)", "Large (1000+)", "Total"] if c in era_pivot.columns]
    era_pivot = era_pivot[tier_cols]
    return era_df, era_pivot


def query3_sql(engine) -> pd.DataFrame:
    sql = """
    WITH yearly_stats AS (
        SELECT year_id, COUNT(*) AS sets_released, SUM(num_parts) AS total_parts
        FROM fact_sets
        GROUP BY year_id
    ),
    yoy AS (
        SELECT
            year_id,
            sets_released,
            LAG(sets_released) OVER (ORDER BY year_id) AS prev_year_sets,
            total_parts,
            LAG(total_parts) OVER (ORDER BY year_id) AS prev_year_parts
        FROM yearly_stats
    )
    SELECT
        year_id,
        sets_released,
        prev_year_sets,
        ROUND(100.0 * (sets_released - prev_year_sets) / NULLIF(prev_year_sets, 0), 2) AS yoy_sets_pct,
        total_parts,
        ROUND(100.0 * (total_parts - prev_year_parts) / NULLIF(prev_year_parts, 0), 2) AS yoy_parts_pct
    FROM yoy
    WHERE year_id >= 2010
    ORDER BY year_id;
    """
    return pd.read_sql_query(text(sql), engine)


def query3_pandas(sets_df: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        sets_df.groupby("year", as_index=False)
        .agg(sets_released=("set_num", "count"), total_parts=("num_parts", "sum"))
        .sort_values("year")
        .rename(columns={"year": "year_id"})
    )
    yearly["prev_year_sets"] = yearly["sets_released"].shift(1)
    yearly["prev_year_parts"] = yearly["total_parts"].shift(1)
    yearly["yoy_sets_pct"] = (100.0 * (yearly["sets_released"] - yearly["prev_year_sets"]) / yearly["prev_year_sets"]).round(2)
    yearly["yoy_parts_pct"] = (100.0 * (yearly["total_parts"] - yearly["prev_year_parts"]) / yearly["prev_year_parts"]).round(2)

    out = yearly.loc[yearly["year_id"] >= 2010, [
        "year_id", "sets_released", "prev_year_sets", "yoy_sets_pct", "total_parts", "yoy_parts_pct"
    ]].copy()
    out["prev_year_sets"] = out["prev_year_sets"].astype(np.int64)
    return out.reset_index(drop=True)


def query4_sql(engine) -> pd.DataFrame:
    sql = """
    WITH yearly_avg AS (
        SELECT
            year_id,
            ROUND(AVG(num_parts), 1) AS avg_parts_per_set,
            ROUND(100.0 * AVG(has_minifigs), 1) AS pct_sets_with_minifigs
        FROM fact_sets
        GROUP BY year_id
    )
    SELECT
        year_id,
        avg_parts_per_set,
        ROUND(AVG(avg_parts_per_set) OVER (ORDER BY year_id ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 1) AS ma5_avg_parts,
        pct_sets_with_minifigs,
        ROUND(AVG(pct_sets_with_minifigs) OVER (ORDER BY year_id ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 1) AS ma5_minifig_pct
    FROM yearly_avg
    WHERE year_id >= 2000
    ORDER BY year_id;
    """
    return pd.read_sql_query(text(sql), engine)


def query4_pandas(sets_df: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        sets_df.loc[sets_df["year"] >= 2000]
        .groupby("year", as_index=False)
        .agg(
            avg_parts_per_set=("num_parts", "mean"),
            pct_sets_with_minifigs=("has_minifigs", "mean"),
        )
        .sort_values("year")
        .rename(columns={"year": "year_id"})
        .reset_index(drop=True)
    )
    yearly["avg_parts_per_set"] = yearly["avg_parts_per_set"].round(1)
    yearly["pct_sets_with_minifigs"] = (100.0 * yearly["pct_sets_with_minifigs"]).round(1)
    yearly["ma5_avg_parts"] = yearly["avg_parts_per_set"].rolling(window=5, min_periods=1).mean().round(1)
    yearly["ma5_minifig_pct"] = yearly["pct_sets_with_minifigs"].rolling(window=5, min_periods=1).mean().round(1)

    return yearly[
        ["year_id", "avg_parts_per_set", "ma5_avg_parts", "pct_sets_with_minifigs", "ma5_minifig_pct"]
    ]


def query5_sql(engine) -> pd.DataFrame:
    sql = """
    WITH fig_tiers AS (
        SELECT
            fig_num,
            num_parts,
            total_sets_appeared,
            CASE
                WHEN total_sets_appeared = 1 THEN '1. Exclusive (1 set)'
                WHEN total_sets_appeared BETWEEN 2 AND 4 THEN '2. Limited Reuse (2-4 sets)'
                WHEN total_sets_appeared BETWEEN 5 AND 9 THEN '3. Recurring (5-9 sets)'
                ELSE '4. Evergreen Staple (10+ sets)'
            END AS reuse_tier
        FROM fact_minifigures
    )
    SELECT
        reuse_tier,
        COUNT(*) AS minifigure_count,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_minifigs,
        SUM(total_sets_appeared) AS total_appearances,
        ROUND(100.0 * SUM(total_sets_appeared) / SUM(SUM(total_sets_appeared)) OVER (), 2) AS pct_of_appearances,
        ROUND(AVG(num_parts), 2) AS avg_parts_per_fig
    FROM fig_tiers
    GROUP BY reuse_tier
    ORDER BY reuse_tier;
    """
    return pd.read_sql_query(text(sql), engine)


def query5_pandas(figs_df: pd.DataFrame) -> pd.DataFrame:
    df = figs_df.copy()
    df["reuse_tier"] = pd.cut(
        df["total_sets_appeared"],
        bins=[0, 1, 4, 9, np.inf],
        labels=[
            "1. Exclusive (1 set)",
            "2. Limited Reuse (2-4 sets)",
            "3. Recurring (5-9 sets)",
            "4. Evergreen Staple (10+ sets)",
        ],
    ).astype(str)

    grouped = (
        df.groupby("reuse_tier", as_index=False)
        .agg(
            minifigure_count=("fig_num", "count"),
            total_appearances=("total_sets_appeared", "sum"),
            avg_parts_per_fig=("num_parts", "mean"),
        )
        .sort_values("reuse_tier")
        .reset_index(drop=True)
    )
    grouped["pct_of_minifigs"] = (100.0 * grouped["minifigure_count"] / grouped["minifigure_count"].sum()).round(2)
    grouped["pct_of_appearances"] = (100.0 * grouped["total_appearances"] / grouped["total_appearances"].sum()).round(2)
    grouped["avg_parts_per_fig"] = grouped["avg_parts_per_fig"].round(2)

    return grouped[
        [
            "reuse_tier",
            "minifigure_count",
            "pct_of_minifigs",
            "total_appearances",
            "pct_of_appearances",
            "avg_parts_per_fig",
        ]
    ]


def df_to_markdown(df: pd.DataFrame, include_index: bool = False) -> str:
    """Render a DataFrame as a GitHub-flavored Markdown table without requiring tabulate."""
    frame = df.reset_index() if include_index else df
    headers = [str(c) for c in frame.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in frame.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def compare_frames(name: str, sql_df: pd.DataFrame, pd_df: pd.DataFrame, atol: float = 0.15) -> dict:
    """Assert shape, column, string, and near-exact numeric parity between SQL and pandas."""
    assert list(sql_df.columns) == list(pd_df.columns), (
        f"{name} column mismatch: {sql_df.columns.tolist()} vs {pd_df.columns.tolist()}"
    )
    assert sql_df.shape == pd_df.shape, f"{name} shape mismatch: {sql_df.shape} vs {pd_df.shape}"

    max_diff = 0.0
    for col in sql_df.columns:
        if pd.api.types.is_numeric_dtype(sql_df[col]):
            diff = float(np.max(np.abs(sql_df[col].to_numpy(dtype=float) - pd_df[col].to_numpy(dtype=float))))
            max_diff = max(max_diff, diff)
            assert diff <= atol, f"{name}.{col} numeric diff {diff} exceeds atol={atol}"
        else:
            assert (sql_df[col].astype(str) == pd_df[col].astype(str)).all(), (
                f"{name}.{col} string values differ"
            )

    logger.info("[PARITY PASS] %-38s | shape=%s | max_numeric_diff=%.4f", name, sql_df.shape, max_diff)
    return {"name": name, "rows": len(sql_df), "cols": len(sql_df.columns), "max_diff": round(max_diff, 4)}


def main() -> None:
    if not PHASE1_DB_PATH.exists():
        raise FileNotFoundError(f"Expected Phase 1 SQLite DB at {PHASE1_DB_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{PHASE1_DB_PATH}")
    sets_df, themes_df, figs_df = load_csv_inputs()

    q1_sql, q1_pd = query1_sql(engine), query1_pandas(sets_df, themes_df)
    q2_sql = query2_sql(engine)
    q2_pd, era_pivot = query2_pandas(sets_df)
    q3_sql, q3_pd = query3_sql(engine), query3_pandas(sets_df)
    q4_sql, q4_pd = query4_sql(engine), query4_pandas(sets_df)
    q5_sql, q5_pd = query5_sql(engine), query5_pandas(figs_df)

    checks = [
        compare_frames("Q1: Top 10 Parent Themes", q1_sql, q1_pd),
        compare_frames("Q2: 50-Year Era Complexity Shift", q2_sql, q2_pd),
        compare_frames("Q3: YoY Growth (2010-2025)", q3_sql, q3_pd),
        compare_frames("Q4: 5-Year Moving Average (2000-2025)", q4_sql, q4_pd),
        compare_frames("Q5: Minifigure Reuse Tiers", q5_sql, q5_pd),
    ]

    md_lines = [
        "# Phase 2 — SQL vs Pandas Parity Report (5 Queries)",
        "",
        "All 5 Phase 1 SQL queries were rebuilt using `pandas` (`merge`, `groupby`, `agg`, `pivot_table`, `shift`, `rolling`, `cut`) and compared against SQLite outputs queried via `sqlalchemy`.",
        "",
        "## Parity Summary",
        "",
        "| Query | Shape (rows x cols) | Max Numeric Diff (rounding) | Status |",
        "| --- | --- | --- | --- |",
    ]
    for c in checks:
        md_lines.append(f"| {c['name']} | {c['rows']} x {c['cols']} | {c['max_diff']} | PASS |")

    md_lines.extend(
        [
            "",
            "## Q1 (Pandas): Top 10 Parent Themes",
            "",
            df_to_markdown(q1_pd),
            "",
            "## Q2 Pivot Table (Pandas): Era x Size Tier Set Counts",
            "",
            df_to_markdown(era_pivot, include_index=True),
            "",
            "## Q5 (Pandas): Minifigure Reuse Tiers",
            "",
            df_to_markdown(q5_pd),
            "",
        ]
    )

    report_path = OUTPUT_DIR / "sql_vs_pandas_comparison.md"
    report_path.write_text("\n".join(md_lines), encoding="utf-8")
    logger.info("Saved comparison report -> %s", report_path)


if __name__ == "__main__":
    main()
