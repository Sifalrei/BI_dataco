-- =====================================================================
-- 01_persiapan.sql
-- Membuat skema (schema) dan tabel log. Aman dijalankan berulang kali.
--   stg : area staging (data mentah dan data bersih)
--   dw  : data warehouse (skema bintang)
--   etl : catatan jumlah baris setiap tahap pipeline
--   analitik : view hasil analisis deskriptif dan tabel hasil model
-- =====================================================================
IF SCHEMA_ID(N'stg') IS NULL EXEC(N'CREATE SCHEMA stg');
GO
IF SCHEMA_ID(N'dw') IS NULL EXEC(N'CREATE SCHEMA dw');
GO
IF SCHEMA_ID(N'etl') IS NULL EXEC(N'CREATE SCHEMA etl');
GO
IF SCHEMA_ID(N'analitik') IS NULL EXEC(N'CREATE SCHEMA analitik');
GO
IF OBJECT_ID(N'etl.log_pipeline', N'U') IS NULL
CREATE TABLE etl.log_pipeline (
    log_id        INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    run_id        VARCHAR(20)   NOT NULL,   -- penanda satu kali eksekusi pipeline
    waktu         DATETIME2(0)  NOT NULL,
    tahap         NVARCHAR(50)  NOT NULL,
    objek         NVARCHAR(100) NOT NULL,   -- file, tabel, atau aturan pembersihan
    jumlah_baris  INT           NOT NULL,
    keterangan    NVARCHAR(200) NULL
);
GO
