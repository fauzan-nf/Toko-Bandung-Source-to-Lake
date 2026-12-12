import os
from dotenv import load_dotenv
import boto3
import psycopg2

load_dotenv()

# --- KONEKSI MINIO (S3) ---
def get_minio_client():
    return boto3.client(
        's3',
        endpoint_url=os.getenv('MINIO_ENDPOINT', 'http://localhost:9000'),
        aws_access_key_id=os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
        aws_secret_access_key=os.getenv('MINIO_SECRET_KEY', 'minioadmin'),
        region_name='us-east-1'
    )

# --- KONEKSI POSTGRES ---
def get_pg_conn():
    return psycopg2.connect(
        host=os.getenv('POSTGRES_HOST', 'localhost'),
        port=os.getenv('POSTGRES_PORT', '5434'),
        dbname=os.getenv('POSTGRES_DB', 'toko_db'),
        user=os.getenv('POSTGRES_USER', 'toko_user'),
        password=os.getenv('POSTGRES_PASSWORD', 'toko_password')
    )