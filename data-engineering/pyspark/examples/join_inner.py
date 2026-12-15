from pyspark.sql import SparkSession
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    o = spark.createDataFrame([(1, "A")], ["id", "sku"])
    d = spark.createDataFrame([("A", "food")], ["sku", "category"])
    cat = o.join(d, on="sku", how="inner").collect()[0]["category"]
    spark.stop(); assert cat == "food"; print("PASS")
if __name__ == "__main__": main()
