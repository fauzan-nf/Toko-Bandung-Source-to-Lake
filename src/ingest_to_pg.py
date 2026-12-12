import pandas as pd
import glob
from src.utils import get_pg_conn
from sqlalchemy import create_engine

def run_ingest():
    print("1. Mencari semua file CSV di folder data/source...")
    
    # Cari semua file csv
    all_files = glob.glob("data/source/orders_*.csv")
    
    # Baca dan gabungkan semua file
    df_list = [pd.read_csv(file) for file in all_files]
    df = pd.concat(df_list, ignore_index=True)
    
    print(f"2. Berhasil menggabungkan {len(df)} baris data dari {len(all_files)} file.")
    
    # Koneksi ke Database (Gunakan SQLAlchemy agar pandas senang)
    engine = create_engine('postgresql://toko_user:toko_password@localhost:5434/toko_db')
    
    # Masukkan ke tabel (jika tabel sudah ada, timpa isinya)
    df.to_sql('orders', engine, if_exists='replace', index=False)
    print("3. Data berhasil dimasukkan ke tabel orders di PostgreSQL!")

if __name__ == "__main__":
    run_ingest()