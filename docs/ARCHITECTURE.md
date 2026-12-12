# Arsitektur Pipeline Data Lake Toko Bandung

Pipeline ini menggunakan arsitektur **Medallion** (Raw, Processed, Curated) untuk memastikan data bersih sebelum digunakan oleh tim analis.

## Alur Data (Data Flow)

```text
[PostgreSQL Source]
       |
       | (Extract incremental berdasarkan updated_at)
       v
[MinIO: toko-raw]  ---> (Format: CSV, data apa adanya + metadata)
       |
       | (Spark: Cleansing & Quality Gate)
       v
[MinIO: toko-processed] ---> (Format: Parquet, terpartisi per tanggal 'dt')
       |                      (Data cacat masuk ke folder /quarantine)
       |
       | (Spark: Agregasi)
       v
[MinIO: toko-curated]
   /       \
  v         v
[daily_sales] [product_sales] ---> (Siap dibaca oleh tim analis)