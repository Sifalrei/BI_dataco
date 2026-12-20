-- =====================================================================
-- 06_contoh_query.sql
-- Kumpulan query untuk dibuka di SSMS saat demo. Tidak dijalankan pipeline.
-- =====================================================================
USE DataCoDW;
GO
-- 1. Jumlah baris setiap tahap pada eksekusi terakhir
SELECT tahap, objek, jumlah_baris, keterangan
FROM etl.log_pipeline
WHERE run_id = (SELECT MAX(run_id) FROM etl.log_pipeline)
ORDER BY log_id;

-- 2. Seluruh KPI
SELECT kode, kpi, ROUND(nilai, 2) AS nilai FROM dw.vw_kpi ORDER BY kode;

-- 3. Data mentah dibandingkan dengan data bersih untuk item yang sama
SELECT [Order Item Id], [order date (DateOrders)], [Order Country], [Order Region], [Order Profit Per Order]
FROM stg.dataco_mentah WHERE [Order Item Id] IN ('1', '2', '3');
SELECT order_item_id, order_date, order_country, order_region, profit
FROM stg.dataco_bersih WHERE order_item_id IN (1, 2, 3);

-- 4. Keterlambatan per mode pengiriman (tanpa item batal)
SELECT sh.shipping_mode,
       COUNT(*)                                       AS jumlah_item,
       ROUND(100.0 * SUM(f.is_late) / COUNT(*), 1)    AS persen_terlambat,
       ROUND(1.0 * SUM(f.delay_days) / COUNT(*), 2)   AS rata_selisih_hari
FROM dw.fact_order_item AS f
JOIN dw.dim_shipping     AS sh ON sh.shipping_key = f.shipping_key
JOIN dw.dim_order_status AS s  ON s.order_status_key = f.order_status_key
WHERE s.is_canceled = 0
GROUP BY sh.shipping_mode
ORDER BY persen_terlambat DESC;

-- 5. Penjualan bersih, profit, dan margin per departemen
SELECT p.department_name,
       SUM(f.net_sales)                                     AS net_sales,
       SUM(f.profit)                                        AS profit,
       ROUND(100.0 * SUM(f.profit) / SUM(f.net_sales), 1)   AS margin_persen
FROM dw.fact_order_item AS f
JOIN dw.dim_product AS p ON p.product_key = f.product_key
GROUP BY p.department_name
ORDER BY profit DESC;

-- 6. Hasil analisis deskriptif (tahap 5)
SELECT * FROM analitik.vw_kinerja_mode ORDER BY persen_terlambat DESC;
SELECT * FROM analitik.vw_terlambat_dimensi WHERE dimensi = 'Market' ORDER BY persen_terlambat DESC;
SELECT TOP 10 product_name, profit, persen_kumulatif_profit
FROM analitik.vw_profit_produk ORDER BY peringkat_profit;

-- 7. Hasil model Random Forest (tahap 6)
SELECT * FROM analitik.model_evaluasi;
SELECT * FROM analitik.model_feature_importance ORDER BY penurunan_akurasi DESC;
GO
