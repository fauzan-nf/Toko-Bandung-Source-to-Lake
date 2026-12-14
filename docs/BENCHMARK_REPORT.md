# Laporan Eksperimen Optimasi Spark (Sesi 22)

Dokumen ini merangkum hasil eksperimen optimasi Spark pada dataset Toko Bandung.

## Skenario yang Diuji
- **Baseline (Tanpa Optimasi)**: Menulis DataFrame ke Parquet dengan konfigurasi partisi bawaan Spark.
- **Optimized (Coalesce 1)**: Menggunakan `df.coalesce(1)` sebelum menulis untuk menggabungkan semua partisi menjadi satu file.

## Hasil Benchmark

| Scenario | Run No | Elapsed (sec) | Input Rows | Output Rows | Partitions | Output Bytes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (Tanpa Optimasi) | 1 | 13.95 | 1273 | 1273 | 4 | N/A |
| Optimized (Coalesce 1) | 1 | 10.72 | 1273 | 1273 | 1 | N/A |

Data lengkap tersedia di `outputs/partition_benchmark.csv`.

## Kesimpulan

1. Berdasarkan hasil pengujian, skenario **Baseline** membutuhkan waktu eksekusi **13.95 detik** dengan jumlah partisi sebanyak **4**, sedangkan skenario **Optimized** hanya membutuhkan **10.72 detik** dengan **1 partisi**.
2. Penggunaan `coalesce(1)` berhasil mempercepat proses penulisan data sekitar **23%** (10.72 vs 13.95 detik).
3. Selain lebih cepat, `coalesce` juga efektif untuk mengatasi *small file problem* di MinIO.
4. Dengan hanya menghasilkan 1 file Parquet (bukan 4), proses pembacaan data oleh Spark di masa depan akan jauh lebih efisien.
5. Meskipun waktu penulisan lebih cepat, strategi `coalesce` harus digunakan dengan hati-hati pada data yang sangat besar karena dapat membebani satu mesin (*driver*).
6. Untuk tabel berukuran sedang seperti dataset Toko Bandung ini, strategi `coalesce` terbukti lebih direkomendasikan dibandingkan membiarkan Spark menulis banyak file kecil.