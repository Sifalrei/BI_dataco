# Panduan Dashboard Tableau

Dokumen ini menjelaskan langkah membuat dashboard Tableau untuk menjawab KPI dan pertanyaan bisnis. Dashboard terdiri dari tiga halaman sesuai proposal (Ringkasan, Kinerja Pengiriman, Profitabilitas), ditambah satu *story* untuk presentasi.

## 1. Sumber data

Dashboard memakai **Tableau Desktop Free Edition** (gratis, tanpa batas waktu; unduh di tableau.com/products/desktop-free/download) yang langsung tersambung ke SQL Server. Driver yang dibutuhkan Tableau (ODBC Driver 17 atau 18 for SQL Server) sudah terpasang untuk pipeline.

Sumber data utama adalah view `analitik.vw_tableau_item`, yang dibuat pada tahap 5 pipeline. View ini menggabungkan tabel fakta dengan semua tabel dimensinya, sehingga Tableau cukup membaca satu tabel. Grainnya tetap sama dengan tabel fakta, yaitu satu baris untuk satu item pesanan (180.519 baris, 31 kolom).

Penggabungan dilakukan di database agar rumus KPI di Tableau tetap sederhana. Contohnya, tingkat keterlambatan memakai `is_late` dari tabel fakta dan `is_canceled` dari `dim_order_status` dalam satu rumus. View ini tetap membaca skema bintang dan berfungsi sebagai lapisan penyajian untuk dashboard. Saat demo, angka di dashboard dapat ditunjukkan berasal dari view yang sama dengan query di SSMS.

**Cara menghubungkan:**

1. Pastikan `python run_pipeline.py` sudah dijalankan minimal sampai tahap 5.
2. Di Tableau, pilih **Connect → To a Server → Microsoft SQL Server**.
3. Isi nama server seperti di SSMS (misalnya `localhost\SQLEXPRESS`), pilih **Windows Authentication**, lalu **Sign In**.
4. Pilih database `DataCoDW` dan skema `analitik`, lalu seret view `vw_tableau_item` ke kanvas.

Hasil model Random Forest dibaca sebagai sumber data kedua (**Data → New Data Source**), yaitu tabel `analitik.model_feature_importance` di database yang sama.

**Setelah terhubung:**

1. Pilih **Extract** pada bagian kanan atas halaman Data Source supaya dashboard lebih cepat. **Live** juga bisa dipakai karena datanya hanya 180.519 baris.
2. Klik kanan kolom `Order Item Id`, `Order Id`, `Customer Id`, `Product Id`, dan `Category Id`, lalu pilih **Convert to Dimension**. Kolom ID tidak boleh dijumlahkan.
3. Pastikan `Order Date` dan `Ship Date` bertipe tanggal (ikon kalender).

## 2. Calculated field

Buat calculated field berikut melalui **Analysis → Create Calculated Field**. Nama dan rumus harus sama persis supaya angka dashboard cocok dengan laporan.

| Nama field | Rumus | KPI | Nilai (tanpa filter) |
|---|---|---|---|
| Item Terkirim | `1 - [Is Canceled]` | bantu | – |
| Late Delivery Rate | `SUM([Is Late]) / SUM([Item Terkirim])` | A1 | 57,29% |
| On-Time Delivery Rate | `SUM(IF [Delivery Status] = "Advance shipping" OR [Delivery Status] = "Shipping on time" THEN 1 ELSE 0 END) / SUM([Item Terkirim])` | A2 | 42,71% |
| Rata-rata Selisih Hari | `SUM([Delay Days] * [Item Terkirim]) / SUM([Item Terkirim])` | A3 | 0,57 hari |
| Rata-rata Lama Kirim | `SUM([Days Real] * [Item Terkirim]) / SUM([Item Terkirim])` | A4 | 3,50 hari |
| Rata-rata Hari Jadwal | `SUM([Days Scheduled] * [Item Terkirim]) / SUM([Item Terkirim])` | bantu | – |
| Cancellation Rate | `SUM([Is Canceled]) / COUNT([Order Item Id])` | A5 | 4,30% |
| Profit Margin | `SUM([Profit]) / SUM([Net Sales])` | B3 | 12,00% |
| AOV | `SUM([Net Sales]) / COUNTD([Order Id])` | B4 | $502,71 |
| Persentase Item Rugi | `SUM([Is Loss]) / COUNT([Order Item Id])` | B5 | 18,71% |
| Total Kerugian | `SUM(IF [Profit] < 0 THEN [Profit] ELSE 0 END)` | bantu | −$3.883.547 |
| Pesanan per Pelanggan | `{ FIXED [Customer Id] : COUNTD([Order Id]) }` | bantu | – |
| Repeat Customer Rate | `COUNTD(IF [Pesanan per Pelanggan] > 1 THEN [Customer Id] END) / COUNTD([Customer Id])` | B6 | 56,98% |

KPI B1 dan B2 tidak perlu calculated field: B1 = `SUM([Net Sales])` ($33.054.402) dan B2 = `SUM([Profit])` ($3.966.903).

**Format angka:** klik kanan field → **Default Properties → Number Format**. Pilih *Percentage* dengan 1 desimal untuk KPI berbentuk persen, dan *Currency* untuk Net Sales, Profit, AOV, dan Total Kerugian.

**Catatan keterlambatan:** item yang dibatalkan selalu memiliki `Is Late = 0`. Oleh karena itu, `SUM([Is Late])` sudah otomatis hanya menghitung item terkirim, dan penyebutnya cukup `SUM([Item Terkirim])`.

**Catatan Repeat Customer Rate:** rumus `FIXED` dihitung sebelum filter biasa. Jika nanti ada filter Market atau tanggal dan Repeat Customer Rate harus ikut berubah, klik kanan filter tersebut lalu pilih **Add to Context**.

## 3. Hierarki

Seret field ke atas field lain di panel Data untuk membuat hierarki:

- **Produk:** Department → Category → Product Name. Kategori Electronics ada di dua departemen (Footwear dan Outdoors), jadi analisis kategori sebaiknya selalu lewat hierarki ini.
- **Geografi:** Market → Region → Country → City.

Hierarki ini membuat operasi **drill-down** dan **roll-up** bisa dilakukan langsung di dashboard dengan tanda + dan − pada header.

## 4. Worksheet

Setiap worksheet di bawah ini diberi nama yang sama dengan judulnya.

### Halaman 1 – Ringkasan

| Worksheet | Cara membuat |
|---|---|
| **KPI – Late Delivery Rate** | Seret `Late Delivery Rate` ke **Text** pada Marks. Perbesar ukuran huruf dan beri judul "Late Delivery Rate". |
| **KPI – On-Time Delivery Rate** | Sama seperti di atas, dengan `On-Time Delivery Rate`. |
| **KPI – Net Sales** | `SUM(Net Sales)` ke **Text**. |
| **KPI – Profit** | `SUM(Profit)` ke **Text**. |
| **KPI – Profit Margin** | `Profit Margin` ke **Text**. |
| **Tren Keterlambatan dan Volume** | Columns: `MONTH(Order Date)` (pilih yang hijau/continuous). Rows: `Late Delivery Rate` dan `Order Item Id`. Klik kanan `Order Item Id` di Rows → **Measure → Count**, sehingga ada dua grafik bertumpuk: persentase terlambat dan jumlah item. Mark: Line. Klik kanan sumbu Late Delivery Rate → Edit Axis → mulai dari 0. Tambahkan anotasi pada Oktober 2017: "Volume data turun mulai Okt 2017". |
| **Tren Penjualan dan Profit** | Columns: `MONTH(Order Date)`. Rows: `SUM(Net Sales)` dan `SUM(Profit)` sebagai dua grafik bertumpuk. Mark: Line. Beri anotasi yang sama pada Oktober 2017. |

Jangan memakai *dual axis* untuk dua ukuran yang satuannya berbeda. Dua grafik bertumpuk dengan sumbu waktu yang sama lebih mudah dibaca dan tidak menyesatkan.

### Halaman 2 – Kinerja Pengiriman

| Worksheet | Cara membuat |
|---|---|
| **Keterlambatan per Mode** | Rows: `Shipping Mode`. Columns: `Late Delivery Rate`. Urutkan menurun. Seret `Late Delivery Rate` ke **Label**. Tambahkan `Rata-rata Lama Kirim` dan `Rata-rata Hari Jadwal` ke **Tooltip**. |
| **Jadwal vs Aktual** | Rows: `Shipping Mode`. Columns: `Measure Values`. Pada kartu Measure Values, sisakan `Rata-rata Hari Jadwal` dan `Rata-rata Lama Kirim`. Seret `Measure Names` ke **Color** dan ke Rows (di kanan Shipping Mode). Tampilkan label. |
| **Keterlambatan per Region** | Rows: `Region`. Columns: `Late Delivery Rate`. Urutkan menurun. Tambahkan `SUM(Item Terkirim)` ke **Tooltip** supaya terlihat jumlah datanya. |
| **Peta Keterlambatan** | Klik dua kali `Country`. Seret `Late Delivery Rate` ke **Color** dan `SUM(Item Terkirim)` ke **Tooltip**. Tambahkan `SUM(Item Terkirim)` ke **Filters** dengan minimal 1.000. Filter ini perlu karena 68 negara memiliki kurang dari 100 item, sehingga persentasenya melompat antara 0% dan 100%. Jika ada negara yang tidak dikenali, pilih **Map → Edit Locations**. |
| **Mode × Market** | Rows: `Shipping Mode`. Columns: `Market`. `Late Delivery Rate` ke **Text** dan ke **Color**. Hasilnya tabel *heatmap* yang menunjukkan pola mode pengiriman sama di setiap market. |
| **Feature Importance** | Data source `model_feature_importance`. Rows: `fitur`. Columns: `SUM(penurunan_akurasi)`, format sebagai *Percentage* 2 desimal (0,2096 tampil sebagai 20,96%, artinya akurasi turun 20,96 poin). Urutkan menurun. Beri judul "Permutation importance Random Forest". |

Tambahkan satu **Text** objek di dashboard untuk hasil model: "Akurasi 69,3% (baseline 57,5%). Hampir seluruh kemampuan prediksi berasal dari mode pengiriman." Angka ini berasal dari tabel `analitik.model_evaluasi`.

### Halaman 3 – Profitabilitas

| Worksheet | Cara membuat |
|---|---|
| **Profit per Departemen** | Rows: hierarki `Department`. Columns: `SUM(Profit)`. Urutkan menurun. `Profit Margin` ke **Label**. Klik tanda + pada header Department untuk *drill-down* ke Category dan Product Name. |
| **Margin per Market** | Rows: `Market`. Columns: `Profit Margin`. Urutkan menurun dan tampilkan label. |
| **Segmen Pelanggan** | Rows: `Segment`. Columns: `Measure Names`. Pada Measure Values, sisakan `Profit Margin`, `Repeat Customer Rate`, dan `AOV`. `Measure Values` ke **Text**. |
| **Produk dengan Item Rugi Terbanyak** | Rows: `Product Name`. Columns: `SUM(Is Loss)`. Tambahkan `Product Name` ke **Filters → Top → By field: Top 10 by Sum of Is Loss**. `Total Kerugian` dan `Persentase Item Rugi` ke **Tooltip**. |
| **Pareto Produk** | Columns: `Product Name`, diurutkan menurun berdasarkan `SUM(Profit)`. Rows: `SUM(Profit)`. Klik kanan `SUM(Profit)` → **Quick Table Calculation → Running Total**. Klik kanan lagi → **Edit Table Calculation → Add Secondary Calculation → Percent of Total**. Mark: Line. Tambahkan **Reference Line** konstan 80%. Sembunyikan label produk (klik kanan header → Show Header) supaya tidak penuh. |

## 5. Dashboard

Buat tiga dashboard (**Dashboard → New Dashboard**) dengan ukuran tetap, misalnya 1366 × 768, supaya tampilannya sama di setiap laptop.

| Dashboard | Isi | Kalimat temuan (Text objek) |
|---|---|---|
| **1. Ringkasan** | Lima kartu KPI dalam satu baris, lalu Tren Keterlambatan dan Volume serta Tren Penjualan dan Profit | "57% item terkirim terlambat, dan angka ini stabil setiap bulan." |
| **2. Kinerja Pengiriman** | Keterlambatan per Mode, Jadwal vs Aktual, Peta Keterlambatan atau Keterlambatan per Region, Mode × Market, Feature Importance | "First Class selalu terlambat dan Second Class 80% terlambat. Wilayah hampir tidak berpengaruh." |
| **3. Profitabilitas** | Profit per Departemen, Margin per Market, Segmen Pelanggan, Produk dengan Item Rugi Terbanyak, Pareto Produk | "8 dari 118 produk menghasilkan 80% profit. Item rugi tersebar merata sekitar 18–19% di semua kelompok." |

**Filter:** tampilkan filter `Order Date` (rentang tanggal), `Market`, `Region`, `Department`, `Shipping Mode`, dan `Segment` dalam satu baris di bagian atas setiap dashboard. Klik kanan setiap filter → **Apply to Worksheets → All Using This Data Source**, supaya satu filter berlaku untuk semua grafik. Grafik Feature Importance tidak ikut terfilter karena hasil model bersifat tetap.

**Action:** pada dashboard 2 dan 3, pilih **Dashboard → Actions → Add Action → Filter**. Jadikan Keterlambatan per Mode dan Profit per Departemen sebagai sumber, sehingga mengklik satu batang akan memfilter grafik lain.

**Navigasi:** tambahkan objek **Navigation** di setiap dashboard untuk berpindah antarhalaman.

## 6. Story untuk presentasi

Buat **Story → New Story** dengan urutan berikut:

1. **Kondisi umum:** dashboard Ringkasan. 57% item terlambat, dan margin profit 12%.
2. **Keterlambatan bersifat terus-menerus:** tren bulanan stabil di 55–59%.
3. **Sumber keterlambatan:** First Class terlambat 100% karena barang sampai dalam 2 hari padahal dijanjikan 1 hari. Second Class rata-rata sampai dalam 4 hari padahal dijanjikan 2 hari.
4. **Wilayah dan produk tidak berpengaruh:** rentang keterlambatan antar market kurang dari 1 poin, dan model Random Forest hanya bergantung pada mode pengiriman.
5. **Profit terkonsentrasi:** 8 produk menghasilkan 80% profit, sedangkan item rugi tersebar merata.
6. **Rekomendasi:** sesuaikan janji waktu First/Second Class, tandai pesanan berisiko sejak dibuat, jaga ketersediaan 8 produk utama, dan tinjau kebijakan harga serta diskon secara menyeluruh.

## 7. Pemeriksaan sebelum demo

Tanpa filter apa pun, angka di dashboard harus sama dengan laporan dan view `dw.vw_kpi`:

| Yang diperiksa | Nilai |
|---|---|
| Jumlah baris data source | 180.519 |
| Late Delivery Rate | 57,3% |
| On-Time Delivery Rate | 42,7% |
| Net Sales | $33.054.402 |
| Profit | $3.966.903 |
| Profit Margin | 12,0% |
| First Class / Second Class / Same Day / Standard Class | 100,0% / 79,8% / 47,9% / 39,8% |
| Repeat Customer Rate per segmen | Consumer 57,2%, Corporate 56,8%, Home Office 56,6% |

**Jika pipeline dijalankan ulang:**

- Pilih **Data → Refresh** (koneksi Live) atau **Data → Refresh All Extracts** (koneksi Extract).

**Menyimpan dan berbagi workbook:**

Simpan workbook sebagai `.twb` (workbook tanpa data) di folder `dashboard` pada repositori. Free Edition tidak bisa membagikan packaged workbook (`.twbx`) ke pengguna lain dan tidak bisa mempublikasikan ke Tableau Public. File `.twb` hanya berisi tampilan dan koneksi, sedangkan datanya diambil dari SQL Server di laptop masing-masing. Jika nama server berbeda, Tableau akan meminta koneksi diperbarui saat file dibuka. Uji hal ini di kedua laptop sejak awal.

Gunakan versi Tableau yang sama di kedua laptop. Workbook yang disimpan dengan versi lebih baru tidak bisa dibuka di versi lama.
