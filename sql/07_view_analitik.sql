-- =====================================================================
-- 07_view_analitik.sql
-- Analisis deskriptif dalam bentuk view. Semua angka dihitung langsung
-- dari skema bintang, sehingga bisa dibuka di SSMS dan dipakai dashboard.
-- View nomor 8 (vw_tableau_item) adalah sumber data dashboard Tableau.
--
-- Aturan yang sama dengan KPI di proposal:
--   - tingkat keterlambatan dihitung dari item yang TIDAK dibatalkan
--   - penjualan dan profit dihitung dari SELURUH item
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Tren bulanan (sub-pertanyaan A1 dan B1)
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_tren_bulanan AS
SELECT d.year_month                                                    AS bulan,
       COUNT(*)                                                        AS jumlah_item,
       SUM(s.is_canceled)                                              AS item_batal,
       SUM(1 - s.is_canceled)                                          AS item_terkirim,
       SUM(CASE WHEN s.is_canceled = 0 THEN f.is_late ELSE 0 END)      AS item_terlambat,
       CAST(100.0 * SUM(CASE WHEN s.is_canceled = 0 THEN f.is_late ELSE 0 END)
            / NULLIF(SUM(1 - s.is_canceled), 0) AS DECIMAL(9,2))       AS persen_terlambat,
       CAST(SUM(f.net_sales) AS DECIMAL(18,2))                         AS net_sales,
       CAST(SUM(f.profit) AS DECIMAL(18,2))                            AS profit,
       CAST(100.0 * SUM(f.profit) / SUM(f.net_sales) AS DECIMAL(9,2))  AS margin_persen
FROM dw.fact_order_item  AS f
JOIN dw.dim_date         AS d ON d.date_key = f.order_date_key
JOIN dw.dim_order_status AS s ON s.order_status_key = f.order_status_key
GROUP BY d.year_month;
GO

-- ---------------------------------------------------------------------
-- 2. Kinerja setiap mode pengiriman (sub-pertanyaan A2)
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_kinerja_mode AS
SELECT sh.shipping_mode,
       sh.scheduled_days                                               AS hari_jadwal,
       COUNT(*)                                                        AS item_terkirim,
       SUM(f.is_late)                                                  AS item_terlambat,
       CAST(100.0 * SUM(f.is_late) / COUNT(*) AS DECIMAL(9,2))         AS persen_terlambat,
       CAST(AVG(1.0 * f.days_real) AS DECIMAL(9,2))                    AS rata_hari_aktual,
       CAST(AVG(1.0 * f.delay_days) AS DECIMAL(9,2))                   AS rata_selisih_hari
FROM dw.fact_order_item  AS f
JOIN dw.dim_shipping     AS sh ON sh.shipping_key = f.shipping_key
JOIN dw.dim_order_status AS s  ON s.order_status_key = f.order_status_key
WHERE s.is_canceled = 0
GROUP BY sh.shipping_mode, sh.scheduled_days;
GO

-- ---------------------------------------------------------------------
-- 3. Keterlambatan per dimensi lain (sub-pertanyaan A3)
--    Disusun memanjang (dimensi, nilai) supaya mudah dibandingkan.
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_terlambat_dimensi AS
WITH terkirim AS (
    SELECT f.is_late, g.market, g.region, p.department_name, c.segment, s.payment_type,
           CONCAT(p.category_name, ' (', p.department_name, ')') AS kategori
    FROM dw.fact_order_item  AS f
    JOIN dw.dim_geography    AS g ON g.geography_key = f.geography_key
    JOIN dw.dim_product      AS p ON p.product_key = f.product_key
    JOIN dw.dim_customer     AS c ON c.customer_key = f.customer_key
    JOIN dw.dim_order_status AS s ON s.order_status_key = f.order_status_key
    WHERE s.is_canceled = 0
)
SELECT 'Market' AS dimensi, market AS nilai, COUNT(*) AS item_terkirim,
       CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2)) AS persen_terlambat
FROM terkirim GROUP BY market
UNION ALL
SELECT 'Region', region, COUNT(*), CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2))
FROM terkirim GROUP BY region
UNION ALL
SELECT 'Departemen', department_name, COUNT(*), CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2))
FROM terkirim GROUP BY department_name
UNION ALL
SELECT 'Kategori', kategori, COUNT(*), CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2))
FROM terkirim GROUP BY kategori
UNION ALL
SELECT 'Segmen', segment, COUNT(*), CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2))
FROM terkirim GROUP BY segment
UNION ALL
SELECT 'Tipe pembayaran', payment_type, COUNT(*), CAST(100.0 * SUM(is_late) / COUNT(*) AS DECIMAL(9,2))
FROM terkirim GROUP BY payment_type;
GO

-- ---------------------------------------------------------------------
-- 4. Keterlambatan mode pengiriman di setiap market (pendukung A2 dan A3)
--    Untuk melihat apakah pola mode pengiriman sama di semua market.
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_terlambat_mode_market AS
SELECT sh.shipping_mode, g.market,
       COUNT(*)                                                 AS item_terkirim,
       CAST(100.0 * SUM(f.is_late) / COUNT(*) AS DECIMAL(9,2))  AS persen_terlambat
FROM dw.fact_order_item  AS f
JOIN dw.dim_shipping     AS sh ON sh.shipping_key = f.shipping_key
JOIN dw.dim_geography    AS g  ON g.geography_key = f.geography_key
JOIN dw.dim_order_status AS s  ON s.order_status_key = f.order_status_key
WHERE s.is_canceled = 0
GROUP BY sh.shipping_mode, g.market;
GO

-- ---------------------------------------------------------------------
-- 5. Profit per dimensi (sub-pertanyaan B2 dan B3)
--    total_rugi = jumlah profit dari item yang rugi saja (bernilai negatif).
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_profit_dimensi AS
WITH item AS (
    SELECT f.net_sales, f.profit,
           CASE WHEN f.profit < 0 THEN 1 ELSE 0 END        AS rugi,
           CASE WHEN f.profit < 0 THEN f.profit ELSE 0 END AS nilai_rugi,
           g.market, g.region, p.department_name, c.segment,
           CONCAT(p.category_name, ' (', p.department_name, ')') AS kategori
    FROM dw.fact_order_item AS f
    JOIN dw.dim_geography   AS g ON g.geography_key = f.geography_key
    JOIN dw.dim_product     AS p ON p.product_key = f.product_key
    JOIN dw.dim_customer    AS c ON c.customer_key = f.customer_key
),
ringkas AS (
    SELECT 'Departemen' AS dimensi, department_name AS nilai, COUNT(*) AS jumlah_item,
           SUM(net_sales) AS net_sales, SUM(profit) AS profit, SUM(rugi) AS item_rugi, SUM(nilai_rugi) AS total_rugi
    FROM item GROUP BY department_name
    UNION ALL
    SELECT 'Kategori', kategori, COUNT(*), SUM(net_sales), SUM(profit), SUM(rugi), SUM(nilai_rugi)
    FROM item GROUP BY kategori
    UNION ALL
    SELECT 'Market', market, COUNT(*), SUM(net_sales), SUM(profit), SUM(rugi), SUM(nilai_rugi)
    FROM item GROUP BY market
    UNION ALL
    SELECT 'Region', region, COUNT(*), SUM(net_sales), SUM(profit), SUM(rugi), SUM(nilai_rugi)
    FROM item GROUP BY region
    UNION ALL
    SELECT 'Segmen', segment, COUNT(*), SUM(net_sales), SUM(profit), SUM(rugi), SUM(nilai_rugi)
    FROM item GROUP BY segment
)
SELECT dimensi, nilai, jumlah_item,
       CAST(net_sales AS DECIMAL(18,2))                             AS net_sales,
       CAST(profit AS DECIMAL(18,2))                                AS profit,
       CAST(100.0 * profit / net_sales AS DECIMAL(9,2))             AS margin_persen,
       item_rugi,
       CAST(100.0 * item_rugi / jumlah_item AS DECIMAL(9,2))        AS persen_item_rugi,
       CAST(total_rugi AS DECIMAL(18,2))                            AS total_rugi
FROM ringkas;
GO

-- ---------------------------------------------------------------------
-- 6. Profit per produk dan analisis Pareto (sub-pertanyaan B2)
--    persen_kumulatif = porsi profit dari produk peringkat 1 sampai produk ini.
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_profit_produk AS
WITH produk AS (
    SELECT p.product_id, p.product_name, p.category_name, p.department_name,
           COUNT(*)                                            AS jumlah_item,
           SUM(f.net_sales)                                    AS net_sales,
           SUM(f.profit)                                       AS profit,
           SUM(CASE WHEN f.profit < 0 THEN 1 ELSE 0 END)       AS item_rugi,
           SUM(CASE WHEN f.profit < 0 THEN f.profit ELSE 0 END) AS total_rugi
    FROM dw.fact_order_item AS f
    JOIN dw.dim_product     AS p ON p.product_key = f.product_key
    GROUP BY p.product_id, p.product_name, p.category_name, p.department_name
)
SELECT product_id, product_name, category_name, department_name, jumlah_item,
       CAST(net_sales AS DECIMAL(18,2))                          AS net_sales,
       CAST(profit AS DECIMAL(18,2))                             AS profit,
       CAST(100.0 * profit / net_sales AS DECIMAL(9,2))          AS margin_persen,
       item_rugi,
       CAST(100.0 * item_rugi / jumlah_item AS DECIMAL(9,2))     AS persen_item_rugi,
       CAST(total_rugi AS DECIMAL(18,2))                         AS total_rugi,
       ROW_NUMBER() OVER (ORDER BY profit DESC, product_id)      AS peringkat_profit,
       CAST(100.0 * SUM(profit) OVER (ORDER BY profit DESC, product_id ROWS UNBOUNDED PRECEDING)
            / SUM(profit) OVER () AS DECIMAL(9,2))               AS persen_kumulatif_profit
FROM produk;
GO

-- ---------------------------------------------------------------------
-- 7. Segmen pelanggan (sub-pertanyaan B3): margin, AOV, Repeat Customer Rate
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_segmen_pelanggan AS
WITH pelanggan AS (
    SELECT c.segment, f.customer_key, COUNT(DISTINCT f.order_id) AS jumlah_pesanan
    FROM dw.fact_order_item AS f
    JOIN dw.dim_customer    AS c ON c.customer_key = f.customer_key
    GROUP BY c.segment, f.customer_key
),
ulang AS (
    SELECT segment, COUNT(*) AS jumlah_pelanggan,
           SUM(CASE WHEN jumlah_pesanan > 1 THEN 1 ELSE 0 END) AS pelanggan_berulang
    FROM pelanggan GROUP BY segment
),
uang AS (
    SELECT c.segment, COUNT(DISTINCT f.order_id) AS jumlah_pesanan,
           SUM(f.net_sales) AS net_sales, SUM(f.profit) AS profit
    FROM dw.fact_order_item AS f
    JOIN dw.dim_customer    AS c ON c.customer_key = f.customer_key
    GROUP BY c.segment
)
SELECT u.segment, u.jumlah_pelanggan, u.pelanggan_berulang,
       CAST(100.0 * u.pelanggan_berulang / u.jumlah_pelanggan AS DECIMAL(9,2)) AS repeat_customer_rate,
       m.jumlah_pesanan,
       CAST(m.net_sales AS DECIMAL(18,2))                          AS net_sales,
       CAST(m.profit AS DECIMAL(18,2))                             AS profit,
       CAST(100.0 * m.profit / m.net_sales AS DECIMAL(9,2))        AS margin_persen,
       CAST(1.0 * m.net_sales / m.jumlah_pesanan AS DECIMAL(18,2)) AS aov
FROM ulang AS u
JOIN uang  AS m ON m.segment = u.segment;
GO

-- ---------------------------------------------------------------------
-- 8. Sumber data dashboard Tableau
--    Tabel fakta digabungkan (join) dengan semua tabel dimensinya, sehingga
--    Tableau cukup membaca satu tabel. Grain tetap sama dengan tabel fakta:
--    satu baris = satu item produk dalam satu pesanan (180.519 baris).
--    Nama kolom dibuat rapi karena langsung tampil di Tableau.
-- ---------------------------------------------------------------------
CREATE OR ALTER VIEW analitik.vw_tableau_item AS
SELECT f.order_item_id                                 AS [Order Item Id],
       f.order_id                                      AS [Order Id],
       dp.full_date                                    AS [Order Date],
       dk.full_date                                    AS [Ship Date],
       c.customer_id                                   AS [Customer Id],
       c.segment                                       AS [Segment],
       p.product_id                                    AS [Product Id],
       p.product_name                                  AS [Product Name],
       p.category_id                                   AS [Category Id],
       p.category_name                                 AS [Category],
       p.department_name                               AS [Department],
       g.market                                        AS [Market],
       g.region                                        AS [Region],
       g.country                                       AS [Country],
       g.state                                         AS [State],
       g.city                                          AS [City],
       sh.shipping_mode                                AS [Shipping Mode],
       s.payment_type                                  AS [Payment Type],
       s.order_status                                  AS [Order Status],
       s.delivery_status                               AS [Delivery Status],
       s.is_canceled                                   AS [Is Canceled],
       f.is_late                                       AS [Is Late],
       f.days_scheduled                                AS [Days Scheduled],
       f.days_real                                     AS [Days Real],
       f.delay_days                                    AS [Delay Days],
       f.quantity                                      AS [Quantity],
       f.sales                                         AS [Sales],
       f.discount                                      AS [Discount],
       f.net_sales                                     AS [Net Sales],
       f.profit                                        AS [Profit],
       CASE WHEN f.profit < 0 THEN 1 ELSE 0 END        AS [Is Loss]
FROM dw.fact_order_item  AS f
JOIN dw.dim_date         AS dp ON dp.date_key = f.order_date_key
JOIN dw.dim_date         AS dk ON dk.date_key = f.ship_date_key
JOIN dw.dim_customer     AS c  ON c.customer_key = f.customer_key
JOIN dw.dim_product      AS p  ON p.product_key = f.product_key
JOIN dw.dim_geography    AS g  ON g.geography_key = f.geography_key
JOIN dw.dim_shipping     AS sh ON sh.shipping_key = f.shipping_key
JOIN dw.dim_order_status AS s  ON s.order_status_key = f.order_status_key;
GO
