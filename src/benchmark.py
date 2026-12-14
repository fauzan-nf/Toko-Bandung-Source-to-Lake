import os
import time
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Konfigurasi Spark untuk Windows
os.environ['SPARK_LOCAL_HOSTNAME'] = 'localhost'
os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
os.environ['PYSPARK_PYTHON'] = 'python'

def run_benchmark():
    print("1. Memulai Spark Benchmark...")
    spark = (
        SparkSession.builder
        .appName("TokoBenchmark")
        .master("local[*]")
        .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262")
        .getOrCreate()
    ) 

    # Konfigurasi MinIO
    spark._jsc.hadoopConfiguration().set("fs.s3a.endpoint", "http://localhost:9000")
    spark._jsc.hadoopConfiguration().set("fs.s3a.access.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.secret.key", "minioadmin")
    spark._jsc.hadoopConfiguration().set("fs.s3a.path.style.access", "true")

    # Baca data dari processed
    print("2. Membaca data dari toko-processed...")
    df = spark.read.parquet("s3a://toko-processed/orders_data/")

    results = []

    # SKENARIO 1: Baseline (Tanpa Optimasi)
    print("3. Menjalankan Skenario 1 (Baseline - Tanpa Optimasi)...")
    start_time = time.time()
    df.write.mode("overwrite").parquet("s3a://toko-processed/benchmark_baseline/")
    elapsed_baseline = time.time() - start_time
    
    # Hitung partisi dan ukuran (estimasi)
    partitions_baseline = df.rdd.getNumPartitions()
    
    results.append({
        "scenario": "Baseline (Tanpa Optimasi)",
        "run_no": 1,
        "elapsed_sec": round(elapsed_baseline, 2),
        "input_rows": df.count(),
        "output_rows": df.count(),
        "partitions": partitions_baseline,
        "output_bytes": "N/A" # Bisa dicek manual di MinIO
    })

    # SKENARIO 2: Optimasi (Coalesce untuk mengurangi file kecil)
    print("4. Menjalankan Skenario 2 (Optimasi - Coalesce 1 Partisi)...")
    start_time = time.time()
    # Coalesce(1) menggabungkan semua partisi menjadi 1 file besar (menghindari small file problem)
    df.coalesce(1).write.mode("overwrite").parquet("s3a://toko-processed/benchmark_optimized/")
    elapsed_optimized = time.time() - start_time
    
    partitions_optimized = 1
    
    results.append({
        "scenario": "Optimized (Coalesce 1)",
        "run_no": 1,
        "elapsed_sec": round(elapsed_optimized, 2),
        "input_rows": df.count(),
        "output_rows": df.count(),
        "partitions": partitions_optimized,
        "output_bytes": "N/A"
    })

    # Simpan hasil ke CSV
    os.makedirs("outputs", exist_ok=True)
    df_bench = pd.DataFrame(results)
    df_bench.to_csv("outputs/partition_benchmark.csv", index=False)
    print("✅ Berhasil menyimpan hasil benchmark ke outputs/partition_benchmark.csv")
    
    print("\n--- HASIL BENCHMARK ---")
    print(df_bench)
    
    spark.stop()

if __name__ == "__main__":
    run_benchmark()