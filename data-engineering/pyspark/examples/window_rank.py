from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    df = spark.createDataFrame([("A", 5), ("A", 2), ("B", 9)], ["sku", "qty"])
    w = Window.partitionBy("sku").orderBy(F.col("qty").desc())
    rows = df.withColumn("rk", F.rank().over(w)).filter(F.col("rk") == 1).collect()
    spark.stop(); assert {r["sku"] for r in rows} == {"A", "B"}; print("PASS")
if __name__ == "__main__": main()
