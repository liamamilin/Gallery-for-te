from pyspark.sql import SparkSession
from pyspark.sql import functions as F
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    df = spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"])
    rows = df.filter(F.col("id") > 1).select("sku").collect()
    spark.stop(); assert rows[0]["sku"] == "B"; print("PASS")
if __name__ == "__main__": main()
