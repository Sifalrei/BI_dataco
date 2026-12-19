-- =====================================================================
-- 03_staging_bersih.sql
-- Tabel data bersih: tipe data sudah benar, nama kolom sudah seragam,
-- kolom duplikat dan kolom tidak informatif sudah dibuang.
-- =====================================================================
DROP TABLE IF EXISTS stg.dataco_bersih;
GO
CREATE TABLE stg.dataco_bersih (
    order_item_id     INT           NOT NULL PRIMARY KEY,
    order_id          INT           NOT NULL,
    order_date        DATETIME2(0)  NOT NULL,
    ship_date         DATETIME2(0)  NOT NULL,
    payment_type      NVARCHAR(20)  NOT NULL,
    order_status      NVARCHAR(30)  NOT NULL,
    delivery_status   NVARCHAR(30)  NOT NULL,
    shipping_mode     NVARCHAR(30)  NOT NULL,
    days_real         INT           NOT NULL,
    days_scheduled    INT           NOT NULL,
    is_late           INT           NOT NULL,
    customer_id       INT           NOT NULL,
    customer_segment  NVARCHAR(30)  NOT NULL,
    customer_city     NVARCHAR(50)  NOT NULL,
    customer_state    NVARCHAR(10)  NOT NULL,
    customer_country  NVARCHAR(50)  NOT NULL,
    product_id        INT           NOT NULL,
    product_name      NVARCHAR(100) NOT NULL,
    product_price     DECIMAL(10,2) NOT NULL,
    category_id       INT           NOT NULL,
    category_name     NVARCHAR(50)  NOT NULL,
    department_id     INT           NOT NULL,
    department_name   NVARCHAR(50)  NOT NULL,
    order_city        NVARCHAR(100) NOT NULL,
    order_state       NVARCHAR(100) NOT NULL,
    order_country     NVARCHAR(100) NOT NULL,
    order_region      NVARCHAR(50)  NOT NULL,
    market            NVARCHAR(30)  NOT NULL,
    quantity          INT           NOT NULL,
    sales             DECIMAL(10,2) NOT NULL,
    discount          DECIMAL(10,2) NOT NULL,
    discount_rate     DECIMAL(5,2)  NOT NULL,
    net_sales         DECIMAL(10,2) NOT NULL,
    profit            DECIMAL(10,2) NOT NULL,
    profit_ratio      DECIMAL(5,2)  NOT NULL
);
GO
