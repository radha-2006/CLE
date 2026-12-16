import argparse
import time

from pyspark.sql import functions as F

from common import SETS_PARQUET, get_spark

parser = argparse.ArgumentParser()
parser.add_argument("--scale", type=int, default=50)
args = parser.parse_args()

spark = get_spark("shuffle_cache")
df = spark.read.parquet(str(SETS_PARQUET))
for _ in range(max(0, args.scale.bit_length() - 1)):
    df = df.union(df)          # doubles each time, so --scale 50 really gives 32 copies
print("rows:", df.count())


def timed(label, fn):
    t = time.time()
    fn()
    print(f"{label:<36}{time.time() - t:6.2f}s")


print("\n--- narrow vs wide ---")
print("narrow (filter + withColumn), no Exchange:")
df.filter("num_parts > 100").withColumn("x", F.col("num_parts") * 2).explain()
print("wide (groupBy), has Exchange:")
df.groupBy("theme_name").count().explain()

print("\n--- cache ---")
heavy = df.groupBy("theme_name", "year").agg(F.sum("num_parts").alias("parts"))
timed("no cache, run 1", heavy.count)
timed("no cache, run 2", heavy.count)
heavy.cache()
timed("cache, run 1 (fills cache)", heavy.count)
timed("cache, run 2", heavy.count)
timed("cache, run 3", heavy.count)
heavy.unpersist()

print("\n--- repartition vs coalesce ---")
print("now             :", df.rdd.getNumPartitions())
print("repartition(16) :", df.repartition(16).rdd.getNumPartitions(), "(full shuffle)")
print("coalesce(2)     :", df.coalesce(2).rdd.getNumPartitions(), "(no shuffle)")
spark.stop()
