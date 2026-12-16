from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from sqlalchemy import create_engine, text

PHASE2_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = PHASE2_DIR / "src"


def load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


core_mod = load_module("core_oop", SRC_DIR / "01_python_core_and_oop.py")
parity_mod = load_module("sql_pandas_parity", SRC_DIR / "02_sql_to_pandas_parity.py")
cli_mod = load_module("rest_api_cli", SRC_DIR / "03_rest_api_to_parquet_cli.py")
ingest_mod = load_module("mini_project_ingestion", SRC_DIR / "04_mini_project_ingestion.py")


class TestPhase2(unittest.TestCase):
    def test_oop_pipeline_and_big_o(self) -> None:
        csv_path = PHASE2_DIR.parent / "phase 1" / "data" / "lego_sets_1975_2025.csv"
        df = core_mod.LegoSetPipeline(csv_path).run()
        self.assertEqual(len(df), 18540)
        self.assertIn("size_tier", df.columns)
        summary = core_mod.demonstrate_data_structures_and_big_o(df)
        self.assertEqual(summary["total_sets"], 18540)
        self.assertGreater(summary["big_o_benchmark"]["set_speedup_x"], 1.0)

    def test_sql_vs_pandas_parity(self) -> None:
        engine = create_engine(f"sqlite:///{PHASE2_DIR.parent / 'phase 1' / 'lego_1975_2025.db'}")
        try:
            sets_df, themes_df, figs_df = parity_mod.load_csv_inputs()
            parity_mod.compare_frames("Q1", parity_mod.query1_sql(engine), parity_mod.query1_pandas(sets_df, themes_df))
            q2_pd, _ = parity_mod.query2_pandas(sets_df)
            parity_mod.compare_frames("Q2", parity_mod.query2_sql(engine), q2_pd)
            parity_mod.compare_frames("Q3", parity_mod.query3_sql(engine), parity_mod.query3_pandas(sets_df))
            parity_mod.compare_frames("Q4", parity_mod.query4_sql(engine), parity_mod.query4_pandas(sets_df))
            parity_mod.compare_frames("Q5", parity_mod.query5_sql(engine), parity_mod.query5_pandas(figs_df))
        finally:
            engine.dispose()

    def test_rest_cli_offline_json_to_csv_and_parquet(self) -> None:
        sample = [
            {"userId": 1, "id": 1, "title": "  hello   world ", "body": "line1\nline2"},
            {"userId": 2, "id": 2, "title": "second post", "body": "body text"},
            {"userId": 2, "id": 2, "title": "duplicate id", "body": "should drop"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            in_json = tmp_dir / "posts.json"
            out_csv = tmp_dir / "posts.csv"
            out_pq = tmp_dir / "posts.parquet"
            in_json.write_text(json.dumps(sample), encoding="utf-8")

            rc = cli_mod.main([
                "--input-json", str(in_json),
                "--output-csv", str(out_csv),
                "--output-parquet", str(out_pq),
            ])
            self.assertEqual(rc, 0)
            df_csv = pd.read_csv(out_csv)
            df_pq = pd.read_parquet(out_pq, engine="pyarrow")
            self.assertEqual(len(df_csv), 2)
            self.assertEqual(len(df_pq), 2)
            self.assertEqual(df_pq.loc[0, "title"], "hello world")
            self.assertEqual(int(df_pq.loc[0, "title_word_count"]), 2)

    def test_mini_project_idempotent_upsert_and_error_logging(self) -> None:
        sample_weather = {
            "hourly": {
                "time": ["2026-12-15T00:00", "2026-12-15T01:00", "2026-12-15T02:00"],
                "temperature_2m": [14.5, None, 22.0],
                "relative_humidity_2m": [65, 70, 50],
                "wind_speed_10m": [5.2, 6.0, 8.4],
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            in_json = tmp_dir / "weather.json"
            db_path = tmp_dir / "weather.db"
            log_path = tmp_dir / "ingestion.log"
            in_json.write_text(json.dumps(sample_weather), encoding="utf-8")

            rc = ingest_mod.main([
                "--city", "TestCity",
                "--input-json", str(in_json),
                "--db-path", str(db_path),
                "--log-path", str(log_path),
                "--max-runs", "2",
                "--interval-seconds", "0",
            ])
            self.assertEqual(rc, 0)

            engine = create_engine(f"sqlite:///{db_path}")
            try:
                with engine.connect() as conn:
                    obs_cnt = conn.execute(text("SELECT COUNT(*) FROM weather_hourly_observations")).fetchone()[0]
                    run_cnt = conn.execute(text("SELECT COUNT(*) FROM ingestion_runs WHERE status='SUCCESS'")).fetchone()[0]
                self.assertEqual(obs_cnt, 2)
                self.assertEqual(run_cnt, 2)

                with patch.object(ingest_mod, "fetch_weather_payload", side_effect=RuntimeError("simulated outage")):
                    rc_fail = ingest_mod.main([
                        "--city", "TestCity",
                        "--db-path", str(db_path),
                        "--log-path", str(log_path),
                        "--max-runs", "1",
                    ])
                self.assertEqual(rc_fail, 1)
                with engine.connect() as conn:
                    fail_cnt = conn.execute(text("SELECT COUNT(*) FROM ingestion_runs WHERE status='FAILED'")).fetchone()[0]
                self.assertEqual(fail_cnt, 1)
            finally:
                engine.dispose()


if __name__ == "__main__":
    unittest.main(verbosity=2)