from pyspark.sql import SparkSession
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    spark.createDataFrame([(1,), (2,)], ["id"]).createOrReplaceTempView("t")
    n = spark.sql("SELECT COUNT(*) AS c FROM t").collect()[0]["c"]
    spark.stop(); assert n == 2; print("PASS")
if __name__ == "__main__": main()
