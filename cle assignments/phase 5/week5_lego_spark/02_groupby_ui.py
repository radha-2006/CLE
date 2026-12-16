import argparse
import time

from pyspark.sql import functions as F

from common import SETS_PARQUET, THEMES_PARQUET, get_spark

parser = argparse.ArgumentParser()
parser.add_argument("--hold", type=int, default=0)
args = parser.parse_args()

spark = get_spark("groupby_ui")
sc = spark.sparkContext
print("Spark UI:", sc.uiWebUrl)

sets = spark.read.parquet(str(SETS_PARQUET))
themes = spark.read.parquet(str(THEMES_PARQUET))

agg = sets.groupBy("parent_theme", "year").agg(F.count("*").alias("sets"), F.sum("num_parts").alias("parts"))
print("\n=== groupBy plan (Exchange = shuffle) ===")
agg.explain()

sc.setJobGroup("groupby", "parent_theme/year aggregation")
agg.collect()

tracker = sc.statusTracker()
print("\n=== jobs and stages ===")
for job_id in tracker.getJobIdsForGroup("groupby"):
    for stage_id in tracker.getJobInfo(job_id).stageIds:
        s = tracker.getStageInfo(stage_id)
        print(f"job {job_id} stage {stage_id}: {s.numTasks} tasks")

print("\n=== join plan (look for BroadcastHashJoin) ===")
sets.join(themes.select("theme_name", "total_sets"), "theme_name").explain()

print("""
In the UI: Jobs -> click the groupBy job -> stages. Note the Shuffle Write on the first stage and
the Shuffle Read on the second, and compare their size to the input size. SQL tab shows the DAG.
""")
if args.hold:
    time.sleep(args.hold)
spark.stop()
