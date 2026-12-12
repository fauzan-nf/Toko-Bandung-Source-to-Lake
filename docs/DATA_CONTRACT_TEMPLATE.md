# Data Contract: Toko Bandung Source-to-Lake

Dokumen ini mendefinisikan struktur data, aturan validasi, dan perilaku pipeline untuk data transaksi Toko Bandung.

## 1. Sumber Data
- **Nama Sumber**: Tabel `orders` di PostgreSQL (`toko_db`).
- **Pemilik Data**: Tim Aplikasi Toko Bandung.
- **Frekuensi Update**: Harian (berdasarkan kolom `updated_at`).

## 2. Skema dan Arti Kolom
| Nama Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `order_id` | Integer | Primary Key. ID unik untuk setiap transaksi. |
| `customer_id` | String | ID pelanggan. Boleh kosong (NULL) untuk pembeli anonim (guest). |
| `product_id` | String | ID produk yang dibeli. Tidak boleh kosong. |
| `qty` | Integer | Jumlah barang yang dibeli. |
| `unit_price` | Integer | Harga satuan barang. |
| `status` | String | Status transaksi (paid, cancelled, shipped, dll). |
| `order_ts` | Timestamp | Waktu transaksi dilakukan. |
| `updated_at` | Timestamp | Waktu terakhir data di-update (digunakan untuk watermark). |

## 3. Aturan Validasi (Quality Gate)
Data yang masuk ke zona `processed` dan `curated` harus memenuhi aturan berikut:
- `order_id` tidak boleh NULL.
- `product_id` tidak boleh NULL.
- `qty` harus lebih besar dari 0 (`qty > 0`).
- `unit_price` harus salah satu dari nilai berikut: `25000`, `50000`, `75000`, `120000`, `250000`.
- Data yang gagal validasi akan dipindahkan ke folder `quarantine_orders` dan tidak akan masuk ke tabel analitik.

## 4. Aturan Deduplikasi
- Primary key `order_id` harus unik. Jika ada data dengan `order_id` yang sama, pipeline akan mengambil data dengan `updated_at` paling baru.