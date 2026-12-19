-- =====================================================================
-- 04_skema_bintang.sql
-- Grain tabel fakta: satu baris = satu item produk dalam satu pesanan.
-- Tabel fakta dihapus lebih dulu karena bergantung pada tabel dimensi.
-- =====================================================================
DROP TABLE IF EXISTS dw.fact_order_item;
DROP TABLE IF EXISTS dw.dim_date;
DROP TABLE IF EXISTS dw.dim_customer;
DROP TABLE IF EXISTS dw.dim_product;
DROP TABLE IF EXISTS dw.dim_geography;
DROP TABLE IF EXISTS dw.dim_shipping;
DROP TABLE IF EXISTS dw.dim_order_status;
GO

CREATE TABLE dw.dim_date (
    date_key      INT          NOT NULL PRIMARY KEY,   -- format YYYYMMDD
    full_date     DATE         NOT NULL UNIQUE,
    day_of_month  INT          NOT NULL,
    day_of_week   INT          NOT NULL,               -- 1 = Senin, 7 = Minggu
    day_name      NVARCHAR(10) NOT NULL,
    week_of_year  INT          NOT NULL,               -- minggu ISO
    month_number  INT          NOT NULL,
    month_name    NVARCHAR(10) NOT NULL,
    quarter       INT          NOT NULL,
    year          INT          NOT NULL,
    year_month    CHAR(7)      NOT NULL                -- contoh: 2017-09
);
GO

CREATE TABLE dw.dim_customer (
    customer_key  INT          NOT NULL PRIMARY KEY,   -- surrogate key
    customer_id   INT          NOT NULL UNIQUE,        -- ID asli dari sumber
    segment       NVARCHAR(30) NOT NULL,
    city          NVARCHAR(50) NOT NULL,
    state         NVARCHAR(10) NOT NULL,
    country       NVARCHAR(50) NOT NULL
);
GO

CREATE TABLE dw.dim_product (
    product_key      INT           NOT NULL PRIMARY KEY,
    product_id       INT           NOT NULL UNIQUE,
    product_name     NVARCHAR(100) NOT NULL,
    product_price    DECIMAL(10,2) NOT NULL,
    category_id      INT           NOT NULL,
    category_name    NVARCHAR(50)  NOT NULL,
    department_id    INT           NOT NULL,
    department_name  NVARCHAR(50)  NOT NULL
);
GO

CREATE TABLE dw.dim_geography (
    geography_key  INT           NOT NULL PRIMARY KEY,
    city           NVARCHAR(100) NOT NULL,
    state          NVARCHAR(100) NOT NULL,
    country        NVARCHAR(100) NOT NULL,
    region         NVARCHAR(50)  NOT NULL,
    market         NVARCHAR(30)  NOT NULL
);
GO

CREATE TABLE dw.dim_shipping (
    shipping_key    INT          NOT NULL PRIMARY KEY,
    shipping_mode   NVARCHAR(30) NOT NULL UNIQUE,
    scheduled_days  INT          NOT NULL
);
GO

CREATE TABLE dw.dim_order_status (                     -- junk dimension
    order_status_key  INT          NOT NULL PRIMARY KEY,
    payment_type      NVARCHAR(20) NOT NULL,
    order_status      NVARCHAR(30) NOT NULL,
    delivery_status   NVARCHAR(30) NOT NULL,
    is_canceled       INT          NOT NULL            -- 1 = Shipping canceled
);
GO

CREATE TABLE dw.fact_order_item (
    order_item_id     INT           NOT NULL PRIMARY KEY,   -- degenerate dimension
    order_id          INT           NOT NULL,               -- degenerate dimension
    order_date_key    INT           NOT NULL,
    ship_date_key     INT           NOT NULL,
    customer_key      INT           NOT NULL,
    product_key       INT           NOT NULL,
    geography_key     INT           NOT NULL,
    shipping_key      INT           NOT NULL,
    order_status_key  INT           NOT NULL,
    quantity          INT           NOT NULL,
    product_price     DECIMAL(10,2) NOT NULL,
    sales             DECIMAL(10,2) NOT NULL,
    discount          DECIMAL(10,2) NOT NULL,
    discount_rate     DECIMAL(5,2)  NOT NULL,
    net_sales         DECIMAL(10,2) NOT NULL,
    profit            DECIMAL(10,2) NOT NULL,
    profit_ratio      DECIMAL(5,2)  NOT NULL,
    days_real         INT           NOT NULL,
    days_scheduled    INT           NOT NULL,
    delay_days        INT           NOT NULL,               -- days_real - days_scheduled
    is_late           INT           NOT NULL,               -- 1 = terlambat, dari Late_delivery_risk
    CONSTRAINT fk_fact_order_date   FOREIGN KEY (order_date_key)   REFERENCES dw.dim_date (date_key),
    CONSTRAINT fk_fact_ship_date    FOREIGN KEY (ship_date_key)    REFERENCES dw.dim_date (date_key),
    CONSTRAINT fk_fact_customer     FOREIGN KEY (customer_key)     REFERENCES dw.dim_customer (customer_key),
    CONSTRAINT fk_fact_product      FOREIGN KEY (product_key)      REFERENCES dw.dim_product (product_key),
    CONSTRAINT fk_fact_geography    FOREIGN KEY (geography_key)    REFERENCES dw.dim_geography (geography_key),
    CONSTRAINT fk_fact_shipping     FOREIGN KEY (shipping_key)     REFERENCES dw.dim_shipping (shipping_key),
    CONSTRAINT fk_fact_order_status FOREIGN KEY (order_status_key) REFERENCES dw.dim_order_status (order_status_key)
);
GO
