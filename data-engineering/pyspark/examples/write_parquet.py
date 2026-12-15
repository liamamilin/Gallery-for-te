import shutil
from pathlib import Path
from pyspark.sql import SparkSession
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    path = Path("_tmp_spark_parquet")
    if path.exists(): shutil.rmtree(path)
    spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"]).write.mode("overwrite").parquet(str(path))
    n = spark.read.parquet(str(path)).count(); spark.stop(); shutil.rmtree(path, ignore_errors=True)
    assert n == 2; print("PASS")
if __name__ == "__main__": main()
