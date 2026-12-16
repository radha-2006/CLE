
from __future__ import annotations

import argparse
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_URL = "https://jsonplaceholder.typicode.com/posts"
DEFAULT_CSV = BASE_DIR / "output" / "api_posts_cleaned.csv"
DEFAULT_PARQUET = BASE_DIR / "output" / "api_posts_cleaned.parquet"

logger = logging.getLogger("phase2.rest_api_cli")


def configure_logging(level_name: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level_name.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )


def build_http_session(retries: int = 3, backoff_factor: float = 0.5) -> requests.Session:
    session = requests.Session()
    retry_cfg = Retry(
        total=retries,
        backoff_factor=backoff_factor,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry_cfg)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_json_records(
    source_url: str, input_json: Path | None, timeout: int
) -> list[dict[str, Any]]:
    if input_json is not None:
        if not input_json.exists():
            raise FileNotFoundError(f"Input JSON path does not exist: {input_json}")
        logger.info("Reading local JSON input from %s", input_json)
        data = json.loads(input_json.read_text(encoding="utf-8"))
    else:
        logger.info("Fetching REST API data from %s (timeout=%ss)", source_url, timeout)
        session = build_http_session()
        resp = session.get(source_url, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()

    if not isinstance(data, list) or not data:
        raise ValueError("Expected a non-empty JSON array of records from source.")
    logger.info("Fetched %d raw JSON records.", len(data))
    return data


def clean_posts_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(records)

    required = {"userId", "id", "title", "body"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected fields in API payload: {sorted(missing)}")

    df = df.rename(columns={"userId": "user_id", "id": "post_id"}).copy()
    df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce")
    df["post_id"] = pd.to_numeric(df["post_id"], errors="coerce")
    df = df.dropna(subset=["user_id", "post_id"]).drop_duplicates(subset=["post_id"])

    df["user_id"] = df["user_id"].astype("int64")
    df["post_id"] = df["post_id"].astype("int64")

    df["title"] = df["title"].fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    df["body"] = df["body"].fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)

    df["title_word_count"] = df["title"].str.split().str.len().astype("int64")
    df["body_char_count"] = df["body"].str.len().astype("int64")
    df["ingested_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    df = df.sort_values("post_id").reset_index(drop=True)
    logger.info("Cleaned DataFrame ready: %d rows, %d columns.", df.shape[0], df.shape[1])
    return df


def save_outputs(df: pd.DataFrame, output_csv: Path, output_parquet: Path) -> None:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    output_parquet.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_csv, index=False)
    df.to_parquet(output_parquet, engine="pyarrow", index=False)

    csv_kb = output_csv.stat().st_size / 1024.0
    pq_kb = output_parquet.stat().st_size / 1024.0
    logger.info(
        "Saved CSV -> %s (%.1f KB) | Parquet -> %s (%.1f KB)",
        output_csv,
        csv_kb,
        output_parquet,
        pq_kb,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch JSON from a public REST API (or local JSON file), clean with pandas, and export CSV + Parquet."
    )
    parser.add_argument(
        "--source-url",
        default=DEFAULT_URL,
        help=f"Public REST API endpoint returning a JSON array (default: {DEFAULT_URL})",
    )
    parser.add_argument(
        "--input-json",
        type=Path,
        default=None,
        help="Optional local JSON file path to read instead of calling --source-url",
    )
    parser.add_argument(
        "--output-csv",
        type=Path,
        default=DEFAULT_CSV,
        help=f"Destination CSV path (default: {DEFAULT_CSV})",
    )
    parser.add_argument(
        "--output-parquet",
        type=Path,
        default=DEFAULT_PARQUET,
        help=f"Destination Parquet path (default: {DEFAULT_PARQUET})",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="HTTP request timeout in seconds (default: 10)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        help="Logging verbosity (default: INFO)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    configure_logging(args.log_level)

    try:
        records = fetch_json_records(args.source_url, args.input_json, args.timeout)
        cleaned_df = clean_posts_dataframe(records)
        save_outputs(cleaned_df, args.output_csv, args.output_parquet)
        return 0
    except requests.RequestException as exc:
        logger.error("HTTP request failed: %s", exc)
        return 1
    except Exception as exc:
        logger.exception("Pipeline failed unexpectedly: %s", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
