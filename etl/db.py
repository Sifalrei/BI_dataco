"""Fungsi bantu untuk berhubungan dengan SQL Server."""
import re

import pandas as pd
import pyodbc

from etl import config


def cari_driver():
    """Memilih driver ODBC SQL Server versi terbaru yang terpasang di laptop."""
    daftar = [d for d in pyodbc.drivers() if re.fullmatch(r"ODBC Driver \d+ for SQL Server", d)]
    if not daftar:
        raise RuntimeError(
            "Driver ODBC untuk SQL Server belum terpasang. "
            "Pasang 'ODBC Driver 18 for SQL Server' dari situs Microsoft."
        )
    return max(daftar, key=lambda d: int(re.search(r"\d+", d).group()))


def buat_koneksi(database, autocommit=False):
    """Membuka koneksi ke sebuah database di SQL Server."""
    bagian = [
        f"DRIVER={{{cari_driver()}}}",
        f"SERVER={config.DB_SERVER}",
        f"DATABASE={database}",
        "TrustServerCertificate=yes",
    ]
    if config.DB_AUTH == "windows":
        bagian.append("Trusted_Connection=yes")
    else:
        password = config.DB_PASSWORD.replace("}", "}}")
        bagian += [f"UID={config.DB_USER}", f"PWD={{{password}}}"]
    return pyodbc.connect(";".join(bagian), autocommit=autocommit, timeout=15)


def siapkan_database():
    """Membuat database jika belum ada, lalu membuat skema dan tabel log."""
    if not re.fullmatch(r"\w+", config.DB_NAME):
        raise ValueError("DB_NAME hanya boleh berisi huruf, angka, dan garis bawah.")
    conn = buat_koneksi("master", autocommit=True)
    conn.execute(f"IF DB_ID(N'{config.DB_NAME}') IS NULL CREATE DATABASE [{config.DB_NAME}]")
    conn.close()

    conn = buat_koneksi(config.DB_NAME)
    jalankan_file_sql(conn, "01_persiapan.sql")
    return conn


def jalankan_file_sql(conn, nama_file):
    """Menjalankan file .sql. Perintah GO dipakai sebagai pemisah, sama seperti di SSMS."""
    isi = (config.FOLDER_SQL / nama_file).read_text(encoding="utf-8")
    for perintah in re.split(r"(?im)^\s*GO\s*$", isi):
        if perintah.strip():
            cursor = conn.execute(perintah)
            while cursor.nextset():   # memastikan galat pada perintah kedua dst. ikut terbaca
                pass
    conn.commit()


def baca_tabel(conn, query):
    """Menjalankan SELECT dan mengembalikan hasilnya sebagai DataFrame."""
    cursor = conn.execute(query)
    kolom = [k[0] for k in cursor.description]
    return pd.DataFrame.from_records([tuple(b) for b in cursor.fetchall()], columns=kolom)


def isi_tabel(conn, tabel, df, ukuran_batch=5000):
    """Memasukkan seluruh isi DataFrame ke tabel, lalu mengembalikan jumlah baris tabel."""
    kolom = ", ".join(f"[{k}]" for k in df.columns)
    tanda_tanya = ", ".join("?" for _ in df.columns)
    perintah = f"INSERT INTO {tabel} ({kolom}) VALUES ({tanda_tanya})"

    # Nilai kosong diubah menjadi None supaya tersimpan sebagai NULL.
    data = df.astype(object).where(df.notna(), None)

    cursor = conn.cursor()
    cursor.fast_executemany = config.DB_FAST
    for awal in range(0, len(data), ukuran_batch):
        potongan = data.iloc[awal:awal + ukuran_batch]
        cursor.executemany(perintah, potongan.values.tolist())
    conn.commit()
    return hitung_baris(conn, tabel)


def hitung_baris(conn, tabel):
    return conn.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0]
