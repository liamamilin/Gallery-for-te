from pyspark.sql import SparkSession
def main() -> None:
    spark = SparkSession.builder.master("local[1]").appName("gallery").getOrCreate()
    print(spark.version); assert spark.version; spark.stop(); print("PASS")
if __name__ == "__main__": main()
