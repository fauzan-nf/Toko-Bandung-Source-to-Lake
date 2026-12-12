# Mini Project 7: Toko Bandung Retail Source-to-Lake

Project ini adalah implementasi End-to-End Data Pipeline untuk Toko Bandung, mengubah data transaksi dari PostgreSQL menjadi tabel analitik yang siap pakai di Data Lake (MinIO).

## Teknologi
- **Database**: PostgreSQL (Docker)
- **Data Lake**: MinIO (Docker) - Arsitektur Raw, Processed, Curated
- **Pemrosesan**: PySpark (Structured Streaming & Batch)
- **Bahasa**: Python 3 (Pandas, Boto3, SQLAlchemy)

## Struktur Folder
- `src/`: Kode Python untuk ETL (`extract.py`, `transform.py`, `curate.py`, `checks.py`).
- `db/`: Script inisialisasi tabel PostgreSQL (`init.sql`).
- `docs/`: Dokumentasi (Data Contract, Arsitektur, Runbook).
- `outputs/`: Hasil Quality Report & Reconciliation.

## Cara Menjalankan (Step-by-Step)

**1. Nyalakan Infrastruktur (Postgres & MinIO)**
```bash
docker compose up -d
```
**2. Extract Data (Postgres -> MinIO Raw)**
```bash
python -m src.extract
```

**3. Transform Data (Cleansing & Quality Gate)**
```bash
python -m src.transform
```

**4. Curate Data (Agregasi untuk Analis)**
```bash
python -m src.curate
```

**5. Jalankan Quality & Reconciliation Check**
```bash
python -m src.checks
```