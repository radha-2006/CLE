import pandas as pd

from common import DATA, SETS_PARQUET, THEMES_PARQUET

pd.read_csv(DATA / "lego_sets_1975_2025.csv").to_parquet(SETS_PARQUET, index=False)
pd.read_csv(DATA / "lego_themes_1975_2025.csv").to_parquet(THEMES_PARQUET, index=False)
print("wrote", SETS_PARQUET.name, "and", THEMES_PARQUET.name)
