from pyspark.sql import SparkSession
from pyspark.sql import functions as F
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    df = spark.createDataFrame([("A", 2), ("B", 1), ("A", 5)], ["sku", "qty"])
    rows = {r["sku"]: r["s"] for r in df.groupBy("sku").agg(F.sum("qty").alias("s")).collect()}
    spark.stop(); assert rows["A"] == 7; print("PASS")
if __name__ == "__main__": main()
