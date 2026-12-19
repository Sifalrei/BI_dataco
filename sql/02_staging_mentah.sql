-- =====================================================================
-- 02_staging_mentah.sql
-- Tabel staging berisi salinan file CSV. Semua kolom bertipe teks dan nama
-- kolom sama dengan CSV, supaya mudah dibandingkan dengan data asli.
-- Lima kolom identitas pelanggan (nama depan, nama belakang, email,
-- password, alamat) TIDAK dimuat, sesuai ketentuan data pribadi.
-- =====================================================================
DROP TABLE IF EXISTS stg.dataco_mentah;
GO
CREATE TABLE stg.dataco_mentah (
    [no_baris] INT NOT NULL PRIMARY KEY,   -- nomor urut baris pada CSV
    [Type] NVARCHAR(100) NULL,
    [Days for shipping (real)] NVARCHAR(100) NULL,
    [Days for shipment (scheduled)] NVARCHAR(100) NULL,
    [Benefit per order] NVARCHAR(100) NULL,
    [Sales per customer] NVARCHAR(100) NULL,
    [Delivery Status] NVARCHAR(100) NULL,
    [Late_delivery_risk] NVARCHAR(100) NULL,
    [Category Id] NVARCHAR(100) NULL,
    [Category Name] NVARCHAR(100) NULL,
    [Customer City] NVARCHAR(100) NULL,
    [Customer Country] NVARCHAR(100) NULL,
    [Customer Id] NVARCHAR(100) NULL,
    [Customer Segment] NVARCHAR(100) NULL,
    [Customer State] NVARCHAR(100) NULL,
    [Customer Zipcode] NVARCHAR(100) NULL,
    [Department Id] NVARCHAR(100) NULL,
    [Department Name] NVARCHAR(100) NULL,
    [Latitude] NVARCHAR(100) NULL,
    [Longitude] NVARCHAR(100) NULL,
    [Market] NVARCHAR(100) NULL,
    [Order City] NVARCHAR(100) NULL,
    [Order Country] NVARCHAR(100) NULL,
    [Order Customer Id] NVARCHAR(100) NULL,
    [order date (DateOrders)] NVARCHAR(100) NULL,
    [Order Id] NVARCHAR(100) NULL,
    [Order Item Cardprod Id] NVARCHAR(100) NULL,
    [Order Item Discount] NVARCHAR(100) NULL,
    [Order Item Discount Rate] NVARCHAR(100) NULL,
    [Order Item Id] NVARCHAR(100) NULL,
    [Order Item Product Price] NVARCHAR(100) NULL,
    [Order Item Profit Ratio] NVARCHAR(100) NULL,
    [Order Item Quantity] NVARCHAR(100) NULL,
    [Sales] NVARCHAR(100) NULL,
    [Order Item Total] NVARCHAR(100) NULL,
    [Order Profit Per Order] NVARCHAR(100) NULL,
    [Order Region] NVARCHAR(100) NULL,
    [Order State] NVARCHAR(100) NULL,
    [Order Status] NVARCHAR(100) NULL,
    [Order Zipcode] NVARCHAR(100) NULL,
    [Product Card Id] NVARCHAR(100) NULL,
    [Product Category Id] NVARCHAR(100) NULL,
    [Product Description] NVARCHAR(100) NULL,
    [Product Image] NVARCHAR(100) NULL,
    [Product Name] NVARCHAR(100) NULL,
    [Product Price] NVARCHAR(100) NULL,
    [Product Status] NVARCHAR(100) NULL,
    [shipping date (DateOrders)] NVARCHAR(100) NULL,
    [Shipping Mode] NVARCHAR(100) NULL
);
GO
