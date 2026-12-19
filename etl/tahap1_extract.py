"""Tahap 1 - Extract: memindahkan file CSV ke tabel staging mentah."""
import pandas as pd

from etl import config, db

TAHAP = "1. Extract"

# Kolom identitas pelanggan tidak dimuat ke database sama sekali.
KOLOM_PRIBADI = [
    "Customer Fname", "Customer Lname", "Customer Email",
    "Customer Password", "Customer Street",
]


def jalankan(conn, log):
    if not config.CSV_PATH.exists():
        raise FileNotFoundError(f"File CSV tidak ditemukan: {config.CSV_PATH}")

    # dtype=str: semua kolom dibaca sebagai teks supaya isinya sama persis dengan CSV.
    # keep_default_na=False: hanya sel yang benar-benar kosong yang dianggap kosong.
    df = pd.read_csv(config.CSV_PATH, encoding="latin-1", dtype=str, keep_default_na=False)
    log.catat(TAHAP, "File CSV", len(df), f"{df.shape[1]} kolom")

    df = df.drop(columns=KOLOM_PRIBADI)
    df = df.mask(df == "")
    df.insert(0, "no_baris", range(1, len(df) + 1))

    db.jalankan_file_sql(conn, "02_staging_mentah.sql")
    jumlah = db.isi_tabel(conn, "stg.dataco_mentah", df)
    log.catat(TAHAP, "stg.dataco_mentah", jumlah, "5 kolom data pribadi tidak dimuat")
