import os

os.environ['SPARK_LOCAL_HOSTNAME'] = 'localhost'
os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum as spark_sum, to_date

def run_curate():
    print("1. Memulai Spark Curate...")
    
    spark = SparkSession.builder \
        .appName("TokoCurate") \
        .master("local[*]") \
        .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262") \
        .getOrCreate()
        
    # Konfigurasi Spark MinIO
    spark._jsc.hadoopConfiguration().set("fs.s3a.endpoint", "http://localhost:9000")
    spark._jsc.hadoopConfiguration().set("fs.s3a.access.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.secret.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.path.style.access", "true")

    # Baca data bersih
    df_valid = spark.read.parquet("s3a://toko-processed/orders_data/")
    df_paid = df_valid

    # Hitung daily_sales
    daily_sales = df_paid.groupBy("dt").agg(
        count("order_id").alias("order_count"),
        spark_sum("qty").alias("item_count"),
        spark_sum(col("qty") * col("unit_price")).alias("revenue")
    )
    
    # Hitung product_sales
    product_sales = df_paid.groupBy("product_id").agg(
        count("order_id").alias("order_count"),
        spark_sum("qty").alias("item_count"),
        spark_sum(col("qty") * col("unit_price")).alias("revenue")
    )
    
    # Simpan ke Curated
    print("2. Menyimpan daily_sales ke toko-curated...")
    daily_sales.write.mode("overwrite").parquet("s3a://toko-curated/daily_sales/")
    
    print("3. Menyimpan product_sales ke toko-curated...")
    product_sales.write.mode("overwrite").parquet("s3a://toko-curated/product_sales/")
    
    print("Curate Selesai.")
    spark.stop()

if __name__ == "__main__":
    run_curate()