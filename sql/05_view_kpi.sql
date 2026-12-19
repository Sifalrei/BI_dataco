-- =====================================================================
-- 05_view_kpi.sql
-- Menghitung seluruh KPI proposal dari data warehouse.
-- Pakai di SSMS:  SELECT * FROM dw.vw_kpi ORDER BY kode;
-- =====================================================================
CREATE OR ALTER VIEW dw.vw_kpi AS
WITH semua AS (          -- seluruh item
    SELECT COUNT(*)                                        AS jml_item,
           COUNT(DISTINCT f.order_id)                      AS jml_pesanan,
           CAST(SUM(f.net_sales) AS FLOAT)                 AS net_sales,
           CAST(SUM(f.profit) AS FLOAT)                    AS profit,
           SUM(CASE WHEN f.profit < 0 THEN 1 ELSE 0 END)   AS item_rugi,
           SUM(s.is_canceled)                              AS item_batal
    FROM dw.fact_order_item AS f
    JOIN dw.dim_order_status AS s ON s.order_status_key = f.order_status_key
),
terkirim AS (            -- item yang tidak dibatalkan
    SELECT COUNT(*)                                        AS jml_item,
           SUM(f.is_late)                                  AS terlambat,
           SUM(CASE WHEN s.delivery_status IN ('Advance shipping', 'Shipping on time')
                    THEN 1 ELSE 0 END)                     AS tepat_waktu,
           SUM(f.delay_days)                               AS total_selisih,
           SUM(f.days_real)                                AS total_hari
    FROM dw.fact_order_item AS f
    JOIN dw.dim_order_status AS s ON s.order_status_key = f.order_status_key
    WHERE s.is_canceled = 0
),
pesanan_pelanggan AS (   -- jumlah pesanan setiap pelanggan
    SELECT customer_key, COUNT(DISTINCT order_id) AS jml_pesanan
    FROM dw.fact_order_item
    GROUP BY customer_key
),
pelanggan AS (
    SELECT COUNT(*) AS jml_pelanggan,
           SUM(CASE WHEN jml_pesanan > 1 THEN 1 ELSE 0 END) AS pelanggan_berulang
    FROM pesanan_pelanggan
)
SELECT 'A1' AS kode, 'Late Delivery Rate (%)' AS kpi, 100.0 * terlambat / jml_item AS nilai FROM terkirim
UNION ALL SELECT 'A2', 'On-Time Delivery Rate (%)',           100.0 * tepat_waktu / jml_item     FROM terkirim
UNION ALL SELECT 'A3', 'Rata-rata selisih hari kirim (hari)', 1.0 * total_selisih / jml_item     FROM terkirim
UNION ALL SELECT 'A4', 'Rata-rata lama pengiriman (hari)',    1.0 * total_hari / jml_item        FROM terkirim
UNION ALL SELECT 'A5', 'Cancellation Rate (%)',               100.0 * item_batal / jml_item      FROM semua
UNION ALL SELECT 'B1', 'Total penjualan bersih ($)',          net_sales                          FROM semua
UNION ALL SELECT 'B2', 'Total profit ($)',                    profit                             FROM semua
UNION ALL SELECT 'B3', 'Profit margin (%)',                   100.0 * profit / net_sales         FROM semua
UNION ALL SELECT 'B4', 'Average Order Value ($)',             1.0 * net_sales / jml_pesanan      FROM semua
UNION ALL SELECT 'B5', 'Persentase item rugi (%)',            100.0 * item_rugi / jml_item       FROM semua
UNION ALL SELECT 'B6', 'Repeat Customer Rate (%)',            100.0 * pelanggan_berulang / jml_pelanggan FROM pelanggan;
GO
