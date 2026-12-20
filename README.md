# Pipeline BI DataCo Smart Supply Chain

Tugas Akhir Mata Kuliah Business Intelligence. Pipeline ini mengolah data mentah DataCo menjadi data warehouse dengan skema bintang di SQL Server, lalu menjalankan analisis deskriptif dan klasifikasi.

```
CSV -> stg.dataco_mentah -> stg.dataco_bersih -> dw (skema bintang) -> validasi KPI -> analitik -> dashboard Tableau
```

## 1. Yang perlu dipasang

1. **SQL Server 2019 atau lebih baru** (edisi Express atau Developer, keduanya gratis) dan **SSMS**.
2. **ODBC Driver 18 for SQL Server** (versi 17 juga bisa).
3. **Python 3.10 atau lebih baru**. Saat instalasi di Windows, centang "Add Python to PATH".

## 2. Persiapan (cukup sekali)

Buka **Command Prompt** di folder proyek ini, lalu jalankan:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Jika memakai **PowerShell** (terminal bawaan VS Code) dan muncul pesan *running scripts is disabled on this system*, jalankan perintah berikut sekali, lalu ulangi aktivasi:

```
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Setelah itu:

1. Unduh `DataCoSupplyChainDataset.csv` dari [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis), lalu letakkan di folder `data`.
2. Buka file `.env` dan isi `DB_SERVER` dengan nama server yang muncul di SSMS saat Connect, misalnya `localhost\SQLEXPRESS`.

Database `DataCoDW` dibuat otomatis, jadi tidak perlu dibuat manual.

## 3. Menjalankan pipeline

```
python run_pipeline.py
```

Seluruh tahap membutuhkan waktu sekitar 3–5 menit, dan sebagian besar dipakai oleh tahap 6. Untuk mengulang sebagian tahap:

```
python run_pipeline.py --tahap 3     (hanya tahap 3)
python run_pipeline.py --mulai 5     (tahap 5 sampai akhir)
```

| Tahap | Isi | File |
|---|---|---|
| 1 | Extract: CSV ke `stg.dataco_mentah` | `etl/tahap1_extract.py` |
| 2 | Transform: pembersihan ke `stg.dataco_bersih` | `etl/tahap2_bersih.py` |
| 3 | Transform dan load: skema bintang di skema `dw` | `etl/tahap3_dw.py` |
| 4 | Validasi jumlah baris, total uang, dan KPI | `etl/tahap4_validasi.py` |
| 5 | Analisis deskriptif: view di skema `analitik` (termasuk `vw_tableau_item` untuk dashboard), CSV, dan 7 grafik | `etl/tahap5_deskriptif.py`, `sql/07_view_analitik.sql` |
| 6 | Klasifikasi keterlambatan dengan Random Forest | `etl/tahap6_klasifikasi.py`, `sql/08_tabel_model.sql` |

Pipeline aman dijalankan berulang kali karena setiap tahap menghapus lalu membuat ulang tabelnya sendiri. Jika tahap 1 atau 2 diulang, jalankan juga tahap sesudahnya.

## 4. Hasil yang seharusnya muncul

| Tabel | Jumlah baris |
|---|---|
| File CSV | 180.519 |
| stg.dataco_mentah | 180.519 |
| stg.dataco_bersih | 180.519 |
| dw.dim_date | 1.133 |
| dw.dim_customer | 20.652 |
| dw.dim_product | 118 |
| dw.dim_geography | 3.772 |
| dw.dim_shipping | 4 |
| dw.dim_order_status | 23 |
| **dw.fact_order_item** | **180.519** |

| Kode | KPI | Nilai |
|---|---|---|
| A1 | Late Delivery Rate | 57,29% |
| A2 | On-Time Delivery Rate | 42,71% |
| A3 | Rata-rata selisih hari kirim | 0,57 hari |
| A4 | Rata-rata lama pengiriman | 3,50 hari |
| A5 | Cancellation Rate | 4,30% |
| B1 | Total penjualan bersih | $33.054.402,04 |
| B2 | Total profit | $3.966.902,97 |
| B3 | Profit margin | 12,00% |
| B4 | Average Order Value | $502,71 |
| B5 | Persentase item rugi | 18,71% |
| B6 | Repeat Customer Rate | 56,98% |

Hasil model Random Forest (max_depth = 10, data uji): akurasi 69,31%, baseline 57,48%, precision kelas terlambat 85,0%, recall 56,6%, dan F1-score 0,68. Angka model bisa sedikit berbeda jika versi scikit-learn berbeda.

Jumlah baris setiap eksekusi tersimpan di tabel `etl.log_pipeline` dan di folder `output`. Grafik dan CSV hasil analitik tersimpan di `output/analitik`. Dashboard Tableau membaca view `analitik.vw_tableau_item` (180.519 baris) langsung dari SQL Server. Query untuk demo di SSMS ada di `sql/06_contoh_query.sql`.

## 5. Jika terjadi masalah

| Pesan | Penyebab dan solusi |
|---|---|
| Driver ODBC untuk SQL Server belum terpasang | Pasang ODBC Driver 18 for SQL Server |
| Server is not found / Login timeout expired | `DB_SERVER` belum sesuai, atau layanan SQL Server belum berjalan. Cek di SQL Server Configuration Manager |
| Login failed for user | Pakai `DB_AUTH=windows`, atau isi `DB_USER` dan `DB_PASSWORD` dengan benar |
| CREATE DATABASE permission denied | Akun belum punya hak membuat database. Login dengan akun yang memasang SQL Server |
| File CSV tidak ditemukan | Letakkan CSV di folder `data` dengan nama yang sama persis |
| Galat saat memasukkan data | Ubah `DB_FAST=0` di `.env`, lalu jalankan ulang (lebih lambat) |
| No module named 'sklearn' atau 'matplotlib' | Jalankan lagi `pip install -r requirements.txt` dengan `.venv` aktif |

## 6. Dokumentasi

- Skema bintang: [docs/ERD.png](docs/ERD.png)
- Kamus data dan aturan pembersihan: [docs/kamus_data.md](docs/kamus_data.md)
- Ringkasan hasil analitik: [docs/hasil_analitik.md](docs/hasil_analitik.md)
- Panduan dashboard Tableau: [docs/panduan_dashboard_tableau.md](docs/panduan_dashboard_tableau.md)

## 7. Sumber data dan alat bantu

Constante, F., Silva, F., & Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* (Version 5) [Data set]. Mendeley Data. https://doi.org/10.17632/8gx2fvg2k6.5. Lisensi CC BY 4.0.

File CSV tidak disertakan di repositori karena ukurannya sekitar 96 MB dan memuat kolom identitas pelanggan. Penyusunan kode dibantu alat AI (Claude).
