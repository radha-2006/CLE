
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

import pandas as pd

PHASE3_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = PHASE3_DIR / "src"


def load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


bench_mod = load_module("format_benchmark", SRC_DIR / "01_csv_vs_parquet_orc_benchmark.py")
sim_mod = load_module("distributed_sim", SRC_DIR / "02_distributed_concepts_sim.py")


class TestPhase3(unittest.TestCase):
    def test_phase2_csv_conversion_and_schema_evolution(self) -> None:
        converted = bench_mod.convert_phase2_csvs()
        self.assertEqual(len(converted), 3)
        for row in converted:
            self.assertGreater(row["csv_kb"], 0)
            self.assertGreater(row["parquet_kb"], 0)

        evo = bench_mod.demo_partitioning_and_schema_evolution()
        self.assertEqual(evo["evolved_col_non_null"], 1)
        self.assertGreater(evo["evolved_col_null_backfilled"], 4000)

    def test_distributed_sim_invariants(self) -> None:
        csv_path = PHASE3_DIR.parent / "phase 1" / "data" / "lego_sets_1975_2025.csv"
        df = pd.read_csv(csv_path)
        mem_stats = sim_mod.measure_chunked_vs_full_load(csv_path, chunk_size=3000)
        self.assertEqual(mem_stats["rows"], 18540)

        sim_stats = sim_mod.simulate_partitioning_and_shuffle(df, num_workers=4)
        self.assertEqual(sim_stats["map_only_shuffle_bytes"], 0)
        self.assertEqual(sim_stats["map_only_mega_sets"], 863)
        self.assertEqual(sum(sim_stats["worker_loads"].values()), 18540)


if __name__ == "__main__":
    unittest.main(verbosity=2)
