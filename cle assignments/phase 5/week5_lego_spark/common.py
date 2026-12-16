from pathlib import Path

from pyspark.sql import SparkSession

DATA = Path(__file__).parent / "data"
SETS_PARQUET = DATA / "lego_sets.parquet"
THEMES_PARQUET = DATA / "lego_themes.parquet"


def get_spark(name="week5", shuffle_partitions=8):
    # local[*]: driver and executors in one process, one task thread per core.
    # Default 200 shuffle partitions is silly for small data, so use 8.
    return (
        SparkSession.builder.appName(name).master("local[*]")
        .config("spark.sql.shuffle.partitions", shuffle_partitions)
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
