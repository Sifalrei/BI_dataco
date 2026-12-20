# Hasil Analitik

Dokumen ini merangkum hasil tahap 5 (analisis deskriptif) dan tahap 6 (klasifikasi). Semua angka berasal dari data warehouse dan muncul kembali setiap kali `python run_pipeline.py` dijalankan. Gambar dan file CSV-nya tersimpan di folder `output/analitik`.

Aturan perhitungan sama dengan proposal: tingkat keterlambatan dihitung dari 172.765 item yang tidak dibatalkan, sedangkan penjualan dan profit dihitung dari seluruh 180.519 item.

## Pertanyaan Bisnis A: Kinerja Pengiriman

### A1. Tren keterlambatan per bulan

Tingkat keterlambatan stabil sepanjang Januari 2015 – Januari 2018, yaitu antara 55,2% (Juli 2016) dan 59,3% (Juni 2016). Tidak ada bulan yang menunjukkan perbaikan atau perburukan. Artinya, keterlambatan adalah masalah yang terus-menerus, bukan kejadian musiman. *(Gambar 1, view `analitik.vw_tren_bulanan`)*

Jumlah item turun dari sekitar 5.200 menjadi sekitar 2.100 per bulan mulai Oktober 2017, tetapi persentase keterlambatannya tetap sama.

### A2. Mode pengiriman

| Mode | Item terkirim | Terlambat | Jadwal | Aktual (rata-rata) |
|---|---|---|---|---|
| First Class | 26.513 | 100,0% | 1 hari | 2,00 hari |
| Second Class | 33.806 | 79,8% | 2 hari | 3,99 hari |
| Same Day | 9.293 | 47,9% | 0 hari | 0,48 hari |
| Standard Class | 103.153 | 39,8% | 4 hari | 3,99 hari |

First Class selalu terlambat karena barang selalu sampai dalam 2 hari, padahal dijanjikan 1 hari. Second Class rata-rata terlambat hampir 2 hari dari jadwal. Standard Class justru rata-rata tepat jadwal. Masalahnya terletak pada **janji waktu layanan premium yang tidak sesuai dengan kemampuan pengiriman**. *(Gambar 2, view `analitik.vw_kinerja_mode`)*

### A3. Market, region, dan kategori

| Dimensi | Rentang tingkat keterlambatan |
|---|---|
| Mode pengiriman | 39,8% – 100,0% |
| Market | 56,8% – 57,7% |
| Region | 51,6% (Canada) – 60,1% (Central Africa) |
| Departemen | 56,8% – 61,4% |
| Kategori | 49,3% – 68,9% |
| Segmen | 57,1% – 57,6% |
| Tipe pembayaran | 56,6% – 57,5% |

Dibandingkan dengan mode pengiriman, perbedaan antar market, region, departemen, segmen, dan tipe pembayaran sangat kecil. Rentang kategori terlihat lebar, tetapi nilai ekstremnya berasal dari kategori kecil (contoh: Golf Bags & Carts hanya 61 item). Untuk 15 kategori yang memiliki minimal 1.000 item, rentangnya hanya 56,9% – 59,8%. Pola mode pengiriman juga sama di kelima market, misalnya First Class terlambat 100% di semua market. *(Gambar 3, view `analitik.vw_terlambat_dimensi` dan `analitik.vw_terlambat_mode_market`)*

**Kesimpulan:** wilayah dan kategori produk tidak perlu diprioritaskan. Prioritas perbaikan ada pada mode First Class dan Second Class.

### A4. Prediksi risiko keterlambatan (Random Forest)

**Data:** 172.765 item tidak dibatalkan, dibagi 70% latih (121.117 item, 44.027 pesanan) dan 30% uji (51.648 item, 18.870 pesanan). Pembagian dilakukan **per pesanan**, bukan per item, karena semua item dalam satu pesanan memiliki status keterlambatan yang sama. Jika dibagi per item, 82% item uji berasal dari pesanan yang item lainnya ada di data latih, sehingga model ikut "melihat" jawabannya. Proporsi item terlambat tetap seimbang (57,2% latih dan 57,5% uji).

**Pemilihan max_depth:**

| max_depth | Akurasi latih | Akurasi uji |
|---|---|---|
| 5 | 69,64% | 69,21% |
| 8 | 70,13% | 69,27% |
| **10 (dipakai)** | **71,01%** | **69,31%** |
| 12 | 71,63% | 69,40% |
| tanpa batas | 90,68% | 64,54% |

Tanpa batas kedalaman, model mengalami overfitting: akurasi latih 90,7%, tetapi akurasi uji turun menjadi 64,5%. Kedalaman 10 dipertahankan sesuai proposal karena akurasi ujinya hampir sama dengan kedalaman 12 (selisih 0,09 poin), tetapi selisih latih–ujinya lebih kecil.

**Evaluasi pada data uji:**

| Metrik | Nilai |
|---|---|
| Akurasi model | 69,31% |
| Baseline (semua ditebak terlambat) | 57,48% |
| Aturan sederhana: terlambat jika First/Second Class | 69,33% |
| Precision kelas terlambat | 85,0% |
| Recall kelas terlambat | 56,6% |
| F1-score kelas terlambat | 0,68 |

Confusion matrix *(Gambar 9)*: dari 29.685 item yang benar-benar terlambat, 16.796 dikenali model dan 12.889 terlewat. Dari 21.963 item yang tidak terlambat, 2.963 salah ditebak terlambat.

**Permutation importance** *(Gambar 8)*: jika kolom `shipping_mode` diacak, akurasi turun 20,96 poin persentase. Delapan kolom lainnya hanya menurunkan akurasi kurang dari 0,1 poin, bahkan sebagian bernilai negatif (mengacaknya tidak mengubah hasil).

**Interpretasi:** risiko keterlambatan **dapat** diprediksi saat pesanan dibuat dengan akurasi 69%, atau 12 poin di atas baseline. Namun, seluruh kemampuan prediksi itu berasal dari mode pengiriman. Akurasi model praktis sama dengan aturan sederhana "terlambat jika First Class atau Second Class". Hasil ini justru memperkuat temuan A2 dan A3: market, region, departemen, segmen, jumlah barang, dan waktu pemesanan tidak berkaitan dengan keterlambatan. Item Same Day dan Standard Class yang terlambat (sekitar 40–48%) tidak dapat diprediksi dari data yang tersedia, sehingga recall kelas terlambat hanya 56,6%.

## Pertanyaan Bisnis B: Profitabilitas

### B1. Tren penjualan bersih dan profit

Sampai September 2017, penjualan bersih stabil di kisaran $0,83 – $1,03 juta per bulan, dan profit di kisaran $87 ribu (Februari 2016) – $132 ribu (Agustus 2017). Total per tahun hampir sama: 2015 $11,09 juta, 2016 $11,06 juta, dan 2017 $10,61 juta. Penurunan tajam mulai Oktober 2017 sejalan dengan berkurangnya jumlah data per bulan, sehingga **tidak boleh ditafsirkan sebagai penurunan bisnis**. *(Gambar 4)*

### B2. Departemen, kategori, dan produk

| Departemen | Profit | Margin | Item rugi |
|---|---|---|---|
| Fan Shop | $1.834.155 | 11,9% | 18,7% |
| Apparel | $881.883 | 12,3% | 18,7% |
| Golf | $497.524 | 12,0% | 19,0% |
| Footwear | $410.223 | 11,4% | 18,6% |
| Book Shop (terendah) | $883 | 7,8% | 19,3% |

Fan Shop menyumbang 46% dari total profit. Kategori dengan profit terbesar adalah Fishing ($756 ribu), Cleats ($495 ribu), dan Camping & Hiking ($427 ribu). *(Gambar 5, view `analitik.vw_profit_dimensi`)*

**Analisis Pareto** *(Gambar 6, view `analitik.vw_profit_produk`)*: **8 dari 118 produk menghasilkan 80% profit**. Kedelapan produk ini juga menyumbang 85% penjualan bersih dan 81% jumlah item. Produk dengan profit terbesar adalah Field & Stream Sportsman 16 Gun Fire Safe ($756 ribu, 19% dari total profit).

**Di mana kerugian terjadi:** persentase item rugi hampir sama di semua departemen (17,7% – 23,5%), market, dan segmen. Kerugian terbesar dalam dolar justru terjadi pada produk terlaris; delapan produk teratas tadi menyumbang 85% dari total kerugian. Artinya, kerugian mengikuti volume penjualan dan tidak terkumpul di produk atau wilayah tertentu. Hanya 3 produk yang total profitnya negatif, dan semuanya bervolume sangat kecil (10–15 item).

### B3. Market dan segmen pelanggan

| Market | Margin | | Segmen | Margin | Repeat Customer Rate | AOV |
|---|---|---|---|---|---|---|
| USCA | 12,39% | | Consumer | 12,08% | 57,2% | $503,07 |
| Africa | 12,23% | | Corporate | 11,99% | 56,8% | $505,17 |
| LATAM | 12,16% | | Home Office | 11,79% | 56,6% | $497,54 |
| Europe | 11,97% | | | | | |
| Pacific Asia | 11,54% | | | | | |

Margin tertinggi ada di USCA dan terendah di Pacific Asia, tetapi selisihnya hanya 0,85 poin. Antar segmen, selisih margin hanya 0,29 poin, dan Repeat Customer Rate serta AOV juga hampir sama. Pada tingkat region, rentang margin lebih lebar, dari 11,0% (Eastern Asia) sampai 15,1% (Southern Africa). *(Gambar 7, view `analitik.vw_segmen_pelanggan`)*

## Bahan untuk rekomendasi

1. **Perbaiki janji waktu First Class dan Second Class.** Pilihannya adalah menyesuaikan jadwal dengan kenyataan (First Class 2 hari, Second Class 4 hari) atau mempercepat prosesnya. Kedua mode ini mencakup 35% item terkirim, tetapi 54% dari seluruh item terlambat.
2. **Gunakan mode pengiriman sebagai peringatan dini.** Pesanan First Class dan Second Class dapat ditandai berisiko terlambat sejak dibuat, sehingga pelanggan diberi estimasi yang realistis.
3. **Jaga ketersediaan 8 produk utama**, karena 80% profit bergantung pada produk tersebut.
4. **Tinjau kebijakan harga dan diskon secara menyeluruh**, bukan per produk atau per wilayah, karena sekitar 18–19% item rugi muncul di semua kelompok.

## Keterbatasan

- Dataset tidak memiliki kolom penyebab keterlambatan atau kerugian. Kata "faktor" dalam laporan berarti karakteristik yang berkaitan, bukan sebab-akibat.
- Volume data berkurang mulai Oktober 2017, dan Januari 2018 hanya mencakup satu bulan.
- Distribusi beberapa kolom terlalu seragam (misalnya tingkat diskon dan persentase item rugi), sehingga data kemungkinan sintetis.
