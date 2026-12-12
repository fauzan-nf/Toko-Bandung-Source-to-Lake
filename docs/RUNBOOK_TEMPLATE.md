# Runbook: Toko Bandung Data Pipeline

Dokumen ini berisi panduan operasional, troubleshooting, dan langkah pemulihan (recovery) jika terjadi kegagalan pada pipeline data Toko Bandung.

## 1. Prosedur Pemulihan Kegagalan (Failure Recovery)

### Skenario A: Proses Mati Setelah Data Masuk ke Raw, Tapi Sebelum Watermark Berubah
*   **Gejala**: Data sudah ada di bucket `toko-raw`, tetapi data tidak muncul di `toko-processed`.
*   **Penyebab**: Koneksi terputus atau server mati saat proses `transform.py` berjalan.
*   **Langkah Pemulihan**: 
    1. Cek koneksi database dan MinIO.
    2. Jalankan ulang proses transform: `python -m src.transform`.
    3. Karena Spark menggunakan mode `overwrite` dan memproses dari file CSV di Raw, proses akan otomatis membaca data yang tertinggal tanpa menggandakan data lama (Idempotent).

### Skenario B: File Raw atau Watermark Terhapus
*   **Gejala**: Proses ekstraksi tiba-tiba gagal atau data di `toko-raw` hilang.
*   **Penyebab**: Kesalahan manusia (human error) atau kegagalan storage.
*   **Langkah Pemulihan**:
    1. Hapus tabel/volume lama jika corrupt.
    2. Jalankan ulang: `python -m src.extract`. Script akan menarik ulang data dari PostgreSQL.

### Skenario C: Sumber Menambahkan Baris dengan Status Tidak Dikenal (Misal: "refunded")
*   **Gejala**: Proses `transform` selesai, tetapi jumlah data di Curated tidak bertambah sesuai ekspektasi.
*   **Penyebab**: Quality Gate mendeteksi status baru yang belum didukung dan membuangnya ke karantina.
*   **Langkah Pemulihan**:
    1. Buka MinIO, cek folder `toko-processed/quarantine_orders/`.
    2. Cek data yang ditolak. Jika status baru tersebut valid secara bisnis, perbarui *Data Contract* dan tambahkan status tersebut ke filter `kondisi_valid` di `src/transform.py`.

---

## 2. Troubleshooting Umum (Khusus Windows)
Karena pipeline ini dijalankan di Windows, beberapa error spesifik sering muncul:

*   **Error: `Invalid Spark URL: spark://...`**
    *   **Penyebab**: Nama komputer (hostname) mengandung karakter garis bawah (`_`).
    *   **Solusi**: Pastikan di `src/transform.py` dan `src/curate.py` terdapat baris:
        `os.environ['SPARK_LOCAL_HOSTNAME'] = 'localhost'`
*   **Error: `java.lang.UnsatisfiedLinkError`**
    *   **Penyebab**: Spark tidak bisa menemukan file `winutils.exe` atau `hadoop.dll` saat menulis file.
    *   **Solusi**: Pastikan folder `C:\hadoop\bin` berisi `winutils.exe` dan `hadoop.dll`, dan environment variable `HADOOP_HOME` sudah di-set. Atau tambahkan konfigurasi `.config("spark.driver.extraJavaOptions", "-Djava.library.path=C:\\hadoop\\bin")` di SparkSession.
*   **Error: `NoSuchBucket` saat upload ke MinIO**
    *   **Penyebab**: Bucket belum dibuat atau Docker baru di-reset.
    *   **Solusi**: Buka MinIO UI (`localhost:9001`), buat ulang 3 bucket: `toko-raw`, `toko-processed`, dan `toko-curated`.

---

## 3. Catatan Reconciliation (Penting)
Saat menjalankan `python -m src.checks`, kamu mungkin melihat status **FAIL** pada metrik `total_orders` dengan selisih beberapa baris (misal selisih 10). 
*   **Ini adalah hal yang NORMAL**. 
*   Selisih tersebut terjadi karena *Quality Gate* mendeteksi data cacat (misal: `qty` = 0 atau harga tidak sesuai) dan memindahkannya ke area karantina. 
*   Selama metrik `total_revenue` bernilai **PASS**, maka integritas finansial data tetap terjaga 100%.