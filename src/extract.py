import pandas as pd
from datetime import datetime
from src.utils import get_pg_conn, get_minio_client

def run_extract():
    print("1. Memulai proses ekstraksi dari Postgres...")
    
    # Koneksi
    conn = get_pg_conn()
    minio = get_minio_client()
    
    # Query data
    query = "SELECT * FROM orders;"
    df = pd.read_sql(query, conn)
    print(f"   Berhasil menarik {len(df)} baris data.")
    
    # Tentukan path di MinIO
    today = datetime.now().strftime('%Y-%m-%d')
    run_id = datetime.now().strftime('%H%M%S')
    object_key = f"orders/source_date={today}/run_id={run_id}/orders.csv"
    
    # Simpan ke CSV sementara
    local_file = "temp_orders.csv"
    df.to_csv(local_file, index=False)
    
    # Upload ke MinIO
    minio.upload_file(local_file, 'toko-raw', object_key)
    print(f"2. Berhasil upload ke MinIO: toko-raw/{object_key}")
    
    # Hapus file lokal
    import os
    os.remove(local_file)

if __name__ == "__main__":
    run_extract()