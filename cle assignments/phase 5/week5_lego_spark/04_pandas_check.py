import pandas as pd
from pyspark.sql import functions as F

from common import DATA, SETS_PARQUET, get_spark

spark = get_spark("check")
spark_res = (spark.read.parquet(str(SETS_PARQUET))
             .groupBy("year").agg(F.count("*").alias("sets"), F.sum("num_parts").alias("parts"))
             .orderBy("year").toPandas())
pd_res = (pd.read_csv(DATA / "lego_sets_1975_2025.csv")
          .groupby("year", as_index=False).agg(sets=("set_num", "count"), parts=("num_parts", "sum"))
          .sort_values("year").reset_index(drop=True))
pd.testing.assert_frame_equal(spark_res, pd_res, check_dtype=False)
print(f"Spark and pandas match on {len(pd_res)} years")
spark.stop()
