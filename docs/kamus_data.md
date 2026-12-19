# Kamus Data – Data Warehouse DataCo

**Grain tabel fakta:** satu baris mewakili satu item produk dalam satu pesanan.

Gambar skema bintang ada di [ERD.png](ERD.png).

## fact_order_item

Tabel fakta. Satu baris mewakili satu item produk dalam satu pesanan. Jumlah baris: 180.519.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| order_item_id | INT | ID unik item pesanan (primary key, degenerate dimension) | Order Item Id |
| order_id | INT | Nomor pesanan, untuk menghitung jumlah pesanan unik (degenerate dimension) | Order Id |
| order_date_key | INT | Kunci ke dim_date untuk tanggal pesan | order date (DateOrders) |
| ship_date_key | INT | Kunci ke dim_date untuk tanggal kirim | shipping date (DateOrders) |
| customer_key | INT | Kunci ke dim_customer | Customer Id |
| product_key | INT | Kunci ke dim_product | Product Card Id |
| geography_key | INT | Kunci ke dim_geography | Order City, State, Country, Region, Market |
| shipping_key | INT | Kunci ke dim_shipping | Shipping Mode |
| order_status_key | INT | Kunci ke dim_order_status | Type, Order Status, Delivery Status |
| quantity | INT | Jumlah unit produk | Order Item Quantity |
| product_price | DECIMAL(10,2) | Harga satuan produk ($) | Product Price |
| sales | DECIMAL(10,2) | Penjualan kotor = harga × jumlah ($) | Sales |
| discount | DECIMAL(10,2) | Nilai potongan harga ($) | Order Item Discount |
| discount_rate | DECIMAL(5,2) | Persentase diskon dalam pecahan (0,00–0,25) | Order Item Discount Rate |
| net_sales | DECIMAL(10,2) | Penjualan bersih = sales − discount ($) | Order Item Total |
| profit | DECIMAL(10,2) | Profit per item; bernilai negatif jika rugi ($) | Order Profit Per Order |
| profit_ratio | DECIMAL(5,2) | Rasio profit terhadap penjualan bersih | Order Item Profit Ratio |
| days_real | INT | Lama pengiriman aktual (hari) | Days for shipping (real) |
| days_scheduled | INT | Lama pengiriman yang dijadwalkan (hari) | Days for shipment (scheduled) |
| delay_days | INT | Selisih hari = days_real − days_scheduled | Kolom turunan |
| is_late | INT | 1 = terlambat, 0 = tidak terlambat atau dibatalkan | Late_delivery_risk |

## dim_date

Dimensi waktu, dipakai dua kali (role-playing) untuk tanggal pesan dan tanggal kirim. Rentang 1 Januari 2015 – 6 Februari 2018. Jumlah baris: 1.133.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| date_key | INT | Kunci tanggal dengan format YYYYMMDD | Dibuat pipeline |
| full_date | DATE | Tanggal lengkap | Dibuat pipeline |
| day_of_month | INT | Tanggal dalam bulan (1–31) | Dibuat pipeline |
| day_of_week | INT | Nomor hari (1 = Senin, 7 = Minggu) | Dibuat pipeline |
| day_name | NVARCHAR(10) | Nama hari | Dibuat pipeline |
| week_of_year | INT | Nomor minggu dalam tahun (ISO) | Dibuat pipeline |
| month_number | INT | Nomor bulan (1–12) | Dibuat pipeline |
| month_name | NVARCHAR(10) | Nama bulan | Dibuat pipeline |
| quarter | INT | Kuartal (1–4) | Dibuat pipeline |
| year | INT | Tahun | Dibuat pipeline |
| year_month | CHAR(7) | Tahun dan bulan, contoh 2017-09 | Dibuat pipeline |

## dim_customer

Dimensi pelanggan. Nama, email, password, dan alamat tidak disimpan. Jumlah baris: 20.652.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| customer_key | INT | Surrogate key | Dibuat pipeline |
| customer_id | INT | ID pelanggan dari sumber | Customer Id |
| segment | NVARCHAR(30) | Segmen: Consumer, Corporate, Home Office | Customer Segment |
| city | NVARCHAR(50) | Kota pelanggan | Customer City |
| state | NVARCHAR(10) | Kode negara bagian pelanggan | Customer State |
| country | NVARCHAR(50) | Negara pelanggan | Customer Country |

## dim_product

Dimensi produk dengan hierarki produk → kategori → departemen. Jumlah baris: 118.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| product_key | INT | Surrogate key | Dibuat pipeline |
| product_id | INT | ID produk dari sumber | Product Card Id |
| product_name | NVARCHAR(100) | Nama produk | Product Name |
| product_price | DECIMAL(10,2) | Harga satuan ($) | Product Price |
| category_id | INT | ID kategori (51 ID) | Category Id |
| category_name | NVARCHAR(50) | Nama kategori (50 nama) | Category Name |
| department_id | INT | ID departemen | Department Id |
| department_name | NVARCHAR(50) | Nama departemen | Department Name |

## dim_geography

Dimensi lokasi tujuan pesanan dengan hierarki kota → negara → region → market. Jumlah baris: 3.772.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| geography_key | INT | Surrogate key | Dibuat pipeline |
| city | NVARCHAR(100) | Kota tujuan | Order City |
| state | NVARCHAR(100) | Provinsi/negara bagian tujuan | Order State |
| country | NVARCHAR(100) | Negara tujuan dalam bahasa Inggris | Order Country |
| region | NVARCHAR(50) | Region tujuan (23 region) | Order Region |
| market | NVARCHAR(30) | Market tujuan (5 market) | Market |

## dim_shipping

Dimensi mode pengiriman. Jumlah baris: 4.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| shipping_key | INT | Surrogate key | Dibuat pipeline |
| shipping_mode | NVARCHAR(30) | Same Day, First Class, Second Class, Standard Class | Shipping Mode |
| scheduled_days | INT | Jumlah hari yang dijadwalkan untuk mode tersebut | Days for shipment (scheduled) |

## dim_order_status

Junk dimension, gabungan tiga atribut status yang jumlah nilainya sedikit. Jumlah baris: 23.

| Kolom | Tipe data | Keterangan | Kolom sumber |
|---|---|---|---|
| order_status_key | INT | Surrogate key | Dibuat pipeline |
| payment_type | NVARCHAR(20) | Tipe pembayaran: CASH, DEBIT, PAYMENT, TRANSFER | Type |
| order_status | NVARCHAR(30) | Status pesanan (9 nilai) | Order Status |
| delivery_status | NVARCHAR(30) | Status pengiriman (4 nilai) | Delivery Status |
| is_canceled | INT | 1 = Shipping canceled. Dipakai untuk mengeluarkan item batal dari KPI A1–A4 | Kolom turunan |

## Aturan pembersihan data

| Aturan | Hasil |
|---|---|
| Kolom data pribadi tidak dimuat (nama depan, nama belakang, email, password, alamat) | 5 kolom |
| Kolom duplikat dibuang setelah dipastikan isinya sama | 6 kolom |
| Kolom tidak informatif dibuang (Product Description, Product Status, Product Image, Order Zipcode) | 4 kolom |
| Kolom yang tidak dipakai dibuang (Latitude, Longitude, Customer Zipcode) | 3 kolom |
| Baris duplikat dibuang | 0 baris |
| Spasi berlebih dirapikan | 21.199 baris berubah |
| Alamat yang kolomnya bergeser diperbaiki memakai kode pos | 3 baris berubah |
| Nama negara diterjemahkan ke bahasa Inggris (negara pesanan dan negara pelanggan) | 159.308 baris berubah |
| Baris tidak valid dibuang (jumlah ≤ 0, penjualan ≤ 0, tanggal kirim sebelum tanggal pesan) | 0 baris |

Dari 53 kolom, tersisa 35 kolom pada data bersih.

## Catatan keterbatasan data

- **is_late diambil dari Late_delivery_risk, bukan dari delay_days > 0.** Ada 4.423 item batal yang delay_days-nya positif, padahal barangnya tidak pernah dikirim.
- **Kategori Electronics memiliki dua ID**, yaitu 13 (Footwear) dan 37 (Outdoors). Gunakan category_id jika kategori dikelompokkan tanpa departemen.
- **Sebagian nama kota dan provinsi sudah rusak dari sumbernya**, contohnya `Bra?ov`. Nama ini dibiarkan karena tidak memengaruhi KPI.
- **Jumlah data turun mulai Oktober 2017**, dari sekitar 5.200 menjadi sekitar 2.100 baris per bulan. Hal ini tidak boleh langsung ditafsirkan sebagai penurunan penjualan.
