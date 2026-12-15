from pyspark.sql import SparkSession
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    df = spark.createDataFrame([(1, "A"), (2, "B")], ["id", "sku"])
    n = df.count(); spark.stop(); assert n == 2; print("PASS")
if __name__ == "__main__": main()
