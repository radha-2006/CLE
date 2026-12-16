import time

from pyspark.sql import functions as F

from common import SETS_PARQUET, get_spark

spark = get_spark("basics")
sets = spark.read.parquet(str(SETS_PARQUET))

sets.printSchema()
print("rows:", sets.count())                       # count() is an action
print("partitions:", sets.rdd.getNumPartitions())

# transformations are lazy, nothing runs on these lines
t = time.time()
clean = (
    sets.filter(F.col("num_parts") > 0)
    .withColumn("decade", (F.floor(F.col("year") / 10) * 10).cast("int"))
    .withColumn("parts_per_minifig",
                F.when(F.col("num_minifigs") > 0, F.col("num_parts") / F.col("num_minifigs")))
    .withColumn("is_big", F.col("num_parts") >= 1000)
)
print(f"\nbuilding the plan: {time.time() - t:.3f}s (lazy)")
t = time.time()
n = clean.count()
print(f"first action: {time.time() - t:.3f}s, {n} sets with parts > 0")

print("\nsets and avg parts per decade")
(clean.groupBy("decade")
      .agg(F.count("*").alias("sets"), F.round(F.avg("num_parts"), 1).alias("avg_parts"))
      .orderBy("decade").show())

print("top 10 themes by number of sets")
(clean.groupBy("theme_name").agg(F.count("*").alias("sets"))
      .orderBy(F.desc("sets"), "theme_name").show(10, truncate=False))

print("5 biggest sets")
clean.orderBy(F.desc("num_parts")).select("set_num", "name", "year", "num_parts").show(5, truncate=False)

print("share of big sets (1000+ parts) by decade")
(clean.groupBy("decade")
      .agg(F.round(F.avg(F.col("is_big").cast("int")) * 100, 1).alias("big_pct"))
      .orderBy("decade").show())

spark.stop()
