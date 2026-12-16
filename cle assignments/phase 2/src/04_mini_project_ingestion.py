
from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "ingested_weather.db"
DEFAULT_LOG_PATH = BASE_DIR / "logs" / "ingestion.log"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

logger = logging.getLogger("phase2.mini_project.ingestion")


def setup_logging(log_path: Path, level_name: str = "INFO") -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    level = getattr(logging, level_name.upper(), logging.INFO)

    formatter = logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")

    root = logging.getLogger()
    root.setLevel(level)
    for h in list(root.handlers):
        h.close()
        root.removeHandler(h)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    root.addHandler(stream_handler)

    file_handler = RotatingFileHandler(log_path, maxBytes=512_000, backupCount=3, encoding="utf-8")
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def ensure_schema(engine: Engine) -> None:
    ddl = """
    CREATE TABLE IF NOT EXISTS weather_hourly_observations (
        city                 TEXT NOT NULL,
        observed_at_utc      TEXT NOT NULL,
        temperature_c        REAL NOT NULL,
        temperature_f        REAL NOT NULL,
        relative_humidity    INTEGER NOT NULL,
        wind_speed_kmh       REAL NOT NULL,
        comfort_band         TEXT NOT NULL,
        ingested_at_utc      TEXT NOT NULL,
        PRIMARY KEY (city, observed_at_utc)
    );

    CREATE TABLE IF NOT EXISTS ingestion_runs (
        run_id          INTEGER PRIMARY KEY AUTOINCREMENT,
        city            TEXT NOT NULL,
        source_mode     TEXT NOT NULL,
        rows_upserted   INTEGER NOT NULL,
        status          TEXT NOT NULL,
        error_message   TEXT,
        executed_at_utc TEXT NOT NULL
    );
    """
    with engine.begin() as conn:
        for stmt in ddl.strip().split(";"):
            s = stmt.strip()
            if s:
                conn.execute(text(s))


def fetch_weather_payload(
    city: str,
    latitude: float,
    longitude: float,
    input_json: Path | None,
    timeout: int = 10,
) -> tuple[dict[str, Any], str]:
    if input_json is not None:
        if not input_json.exists():
            raise FileNotFoundError(f"Offline JSON file not found: {input_json}")
        payload = json.loads(input_json.read_text(encoding="utf-8"))
        return payload, f"file:{input_json.name}"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "forecast_days": 3,
        "timezone": "UTC",
    }
    session = build_session()
    logger.info("Requesting Open-Meteo forecast for %s (lat=%.4f, lon=%.4f)", city, latitude, longitude)
    resp = session.get(OPEN_METEO_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json(), "api:open-meteo"


def transform_weather_payload(payload: dict[str, Any], city: str) -> pd.DataFrame:
    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or "time" not in hourly:
        raise ValueError("Invalid Open-Meteo payload: missing 'hourly.time'.")

    df = pd.DataFrame(
        {
            "observed_at_utc": hourly["time"],
            "temperature_c": hourly.get("temperature_2m"),
            "relative_humidity": hourly.get("relative_humidity_2m"),
            "wind_speed_kmh": hourly.get("wind_speed_10m"),
        }
    )

    df["city"] = city.strip()
    df["temperature_c"] = pd.to_numeric(df["temperature_c"], errors="coerce")
    df["relative_humidity"] = pd.to_numeric(df["relative_humidity"], errors="coerce")
    df["wind_speed_kmh"] = pd.to_numeric(df["wind_speed_kmh"], errors="coerce")

    before_cnt = len(df)
    df = df.dropna(subset=["observed_at_utc", "temperature_c", "relative_humidity", "wind_speed_kmh"])
    df = df.drop_duplicates(subset=["city", "observed_at_utc"])
    dropped = before_cnt - len(df)
    if dropped > 0:
        logger.warning("Dropped %d incomplete/duplicate hourly records.", dropped)

    df["relative_humidity"] = df["relative_humidity"].round().astype("int64")
    df["temperature_c"] = df["temperature_c"].round(2)
    df["temperature_f"] = ((df["temperature_c"] * 9.0 / 5.0) + 32.0).round(2)
    df["wind_speed_kmh"] = df["wind_speed_kmh"].round(2)

    temps = df["temperature_c"].to_numpy(dtype=np.float64)
    df["comfort_band"] = np.select(
        [temps < 10.0, temps < 20.0, temps < 30.0],
        ["Cold (<10C)", "Mild (10-20C)", "Warm (20-30C)"],
        default="Hot (30C+)",
    )
    df["ingested_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return df[
        [
            "city",
            "observed_at_utc",
            "temperature_c",
            "temperature_f",
            "relative_humidity",
            "wind_speed_kmh",
            "comfort_band",
            "ingested_at_utc",
        ]
    ]


def upsert_observations(engine: Engine, df: pd.DataFrame, city: str, source_mode: str) -> int:
    upsert_sql = text(
        """
        INSERT INTO weather_hourly_observations (
            city, observed_at_utc, temperature_c, temperature_f,
            relative_humidity, wind_speed_kmh, comfort_band, ingested_at_utc
        ) VALUES (
            :city, :observed_at_utc, :temperature_c, :temperature_f,
            :relative_humidity, :wind_speed_kmh, :comfort_band, :ingested_at_utc
        )
        ON CONFLICT(city, observed_at_utc) DO UPDATE SET
            temperature_c     = excluded.temperature_c,
            temperature_f     = excluded.temperature_f,
            relative_humidity = excluded.relative_humidity,
            wind_speed_kmh    = excluded.wind_speed_kmh,
            comfort_band      = excluded.comfort_band,
            ingested_at_utc   = excluded.ingested_at_utc;
        """
    )
    audit_sql = text(
        """
        INSERT INTO ingestion_runs (city, source_mode, rows_upserted, status, error_message, executed_at_utc)
        VALUES (:city, :source_mode, :rows_upserted, 'SUCCESS', NULL, :executed_at_utc);
        """
    )
    records = df.to_dict(orient="records")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with engine.begin() as conn:
        conn.execute(upsert_sql, records)
        conn.execute(
            audit_sql,
            {
                "city": city,
                "source_mode": source_mode,
                "rows_upserted": len(records),
                "executed_at_utc": now_utc,
            },
        )
    return len(records)


def record_failure(engine: Engine, city: str, source_mode: str, err: str) -> None:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO ingestion_runs (city, source_mode, rows_upserted, status, error_message, executed_at_utc)
                VALUES (:city, :source_mode, 0, 'FAILED', :err, :ts);
                """
            ),
            {"city": city, "source_mode": source_mode, "err": err[:500], "ts": now_utc},
        )


def run_once(
    engine: Engine,
    city: str,
    latitude: float,
    longitude: float,
    input_json: Path | None,
    timeout: int,
) -> bool:
    mode_hint = f"file:{input_json.name}" if input_json else "api:open-meteo"
    try:
        payload, source_mode = fetch_weather_payload(city, latitude, longitude, input_json, timeout)
        cleaned_df = transform_weather_payload(payload, city)
        upserted = upsert_observations(engine, cleaned_df, city, source_mode)
        logger.info("Ingestion cycle SUCCESS: %d hourly rows upserted for %s.", upserted, city)
        return True
    except Exception as exc:
        logger.error("Ingestion cycle FAILED for %s: %s", city, exc)
        record_failure(engine, city, mode_hint, str(exc))
        return False


def run_scheduler(
    engine: Engine,
    city: str,
    latitude: float,
    longitude: float,
    input_json: Path | None,
    interval_seconds: int,
    max_runs: int,
    timeout: int,
) -> int:
    run_count = 0
    failures = 0

    try:
        while max_runs == 0 or run_count < max_runs:
            run_count += 1
            logger.info("--- Starting scheduled ingestion run #%d ---", run_count)
            ok = run_once(engine, city, latitude, longitude, input_json, timeout)
            if not ok:
                failures += 1

            if max_runs != 0 and run_count >= max_runs:
                break
            logger.info("Sleeping %d seconds until next scheduled run...", interval_seconds)
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted by user; shutting down cleanly.")

    return 0 if failures < run_count else 1


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scheduled weather API ingestion pipeline landing cleaned data into SQLite."
    )
    parser.add_argument("--city", default="New Delhi", help="City label stored in DB")
    parser.add_argument("--latitude", type=float, default=28.6139, help="Latitude (default: 28.6139)")
    parser.add_argument("--longitude", type=float, default=77.2090, help="Longitude (default: 77.2090)")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH, help="Destination SQLite DB path")
    parser.add_argument("--log-path", type=Path, default=DEFAULT_LOG_PATH, help="Log file path")
    parser.add_argument("--input-json", type=Path, default=None, help="Optional local Open-Meteo JSON file")
    parser.add_argument("--interval-seconds", type=int, default=60, help="Seconds between runs (default: 60)")
    parser.add_argument("--max-runs", type=int, default=1, help="Number of runs (0 = run continuously)")
    parser.add_argument("--timeout", type=int, default=10, help="HTTP timeout in seconds")
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    setup_logging(args.log_path, args.log_level)

    args.db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{args.db_path}")
    try:
        ensure_schema(engine)
        return run_scheduler(
            engine=engine,
            city=args.city,
            latitude=args.latitude,
            longitude=args.longitude,
            input_json=args.input_json,
            interval_seconds=args.interval_seconds,
            max_runs=args.max_runs,
            timeout=args.timeout,
        )
    finally:
        engine.dispose()
        for h in list(logging.getLogger().handlers):
            h.close()
            logging.getLogger().removeHandler(h)


if __name__ == "__main__":
    raise SystemExit(main())
