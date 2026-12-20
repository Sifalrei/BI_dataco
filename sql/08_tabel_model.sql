-- =====================================================================
-- 08_tabel_model.sql
-- Tabel untuk menyimpan hasil model Random Forest (tahap 6).
-- =====================================================================
DROP TABLE IF EXISTS analitik.model_evaluasi;
DROP TABLE IF EXISTS analitik.model_confusion_matrix;
DROP TABLE IF EXISTS analitik.model_feature_importance;
DROP TABLE IF EXISTS analitik.model_pemilihan_kedalaman;
GO

CREATE TABLE analitik.model_evaluasi (
    metrik  NVARCHAR(50) NOT NULL PRIMARY KEY,
    nilai   FLOAT        NOT NULL
);
GO

CREATE TABLE analitik.model_confusion_matrix (
    aktual    NVARCHAR(20) NOT NULL,
    prediksi  NVARCHAR(20) NOT NULL,
    jumlah    INT          NOT NULL
);
GO

CREATE TABLE analitik.model_feature_importance (
    fitur              NVARCHAR(50) NOT NULL PRIMARY KEY,
    penurunan_akurasi  FLOAT        NOT NULL,   -- rata-rata dari beberapa kali pengacakan
    simpangan_baku     FLOAT        NOT NULL
);
GO

CREATE TABLE analitik.model_pemilihan_kedalaman (
    max_depth      NVARCHAR(20) NOT NULL PRIMARY KEY,
    akurasi_latih  FLOAT        NOT NULL,
    akurasi_uji    FLOAT        NOT NULL
);
GO
