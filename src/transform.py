import os

os.environ['SPARK_LOCAL_HOSTNAME'] = 'localhost'
os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, lower, trim, when
from src.utils import get_minio_client

def run_transform():
    print("1. Memulai Spark Transform...")
    
    spark = SparkSession.builder \
        .appName("TokoTransform") \
        .master("local[*]") \
        .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262") \
        .config("spark.hadoop.io.native.lib.available", "false") \
        .config("spark.hadoop.hadoop.native.lib", "false") \
        .getOrCreate()
        
    # Konfigurasi Spark untuk MinIO
    spark._jsc.hadoopConfiguration().set("fs.s3a.endpoint", "http://localhost:9000")
    spark._jsc.hadoopConfiguration().set("fs.s3a.access.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.secret.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.path.style.access", "true")
    spark._jsc.hadoopConfiguration().set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")

    # 2. Baca data dari MinIO (raw)
    df_raw = spark.read.csv("s3a://toko-raw/orders/source_date=*/run_id=*/orders.csv", header=True, inferSchema=True)

    # Preprocessing data
    # Bersihkan spasi (trim) dan ubah ke huruf kecil (lower)
    df_raw = df_raw.withColumn("status_clean", lower(trim(col("status"))))

    #Perbaiki typo 'payed' menjadi 'paid'
    df_raw = df_raw.withColumn(
    "status_clean", 
    when(col("status_clean") == "payed", "paid").otherwise(col("status_clean"))
)
    
    # 3. Quality Gate
    valid_prices = [25000, 50000, 75000, 120000, 250000]
    
    kondisi_valid = (
        (col("qty") > 0) & 
        (col("unit_price").isin(valid_prices)) & 
        (col("order_id").isNotNull()) & 
        (col("status_clean").isin("paid", "cancelled"))
    )

    # Data Valid
    df_valid = df_raw.filter(kondisi_valid).withColumn("dt", to_date(col("order_ts")))
    
    # CEK JUMLAH BARIS SEBELUM DITULIS
    print(f"Jumlah baris data valid: {df_valid.count()}")
    
    # Data Ditolak
    df_invalid = df_raw.filter(~kondisi_valid).withColumn("dt", to_date(col("order_ts")))
    
    # 4. Simpan ke Processed & Quarantine
    print("2. Menulis data valid ke toko-processed...")
    # Gunakan mode overwrite, tapi pastikan folder tujuan bersih
    df_valid.write.mode("overwrite").partitionBy("dt").parquet("s3a://toko-processed/orders_data/")
    
    print("3. Menulis data ditolak ke toko-processed (karantina)...")
    df_invalid.write.mode("overwrite").parquet("s3a://toko-processed/quarantine_orders/")
    
    print("Transform Selesai.")
    spark.stop()

if __name__ == "__main__":
    run_transform()