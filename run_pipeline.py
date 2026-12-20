"""Menjalankan pipeline BI DataCo dari data mentah sampai hasil analitik.

Seluruh tahap      : python run_pipeline.py
Satu tahap saja    : python run_pipeline.py --tahap 3
Mulai dari tahap 5 : python run_pipeline.py --mulai 5
"""
import argparse
import sys
import time

import pyodbc

from etl import (config, db, tahap1_extract, tahap2_bersih, tahap3_dw, tahap4_validasi,
                 tahap5_deskriptif, tahap6_klasifikasi)
from etl.log import Pencatat

DAFTAR_TAHAP = {
    1: ("Extract: CSV ke staging mentah", tahap1_extract),
    2: ("Transform: pembersihan data", tahap2_bersih),
    3: ("Transform dan load: skema bintang", tahap3_dw),
    4: ("Validasi jumlah baris dan KPI", tahap4_validasi),
    5: ("Analisis deskriptif", tahap5_deskriptif),
    6: ("Klasifikasi keterlambatan (Random Forest)", tahap6_klasifikasi),
}


def main():
    parser = argparse.ArgumentParser(description="Pipeline BI DataCo Supply Chain")
    parser.add_argument("--tahap", type=int, choices=DAFTAR_TAHAP, help="jalankan satu tahap saja")
    parser.add_argument("--mulai", type=int, choices=DAFTAR_TAHAP, help="jalankan dari tahap ini sampai akhir")
    pilihan = parser.parse_args()
    if pilihan.tahap:
        nomor_tahap = [pilihan.tahap]
    else:
        nomor_tahap = [n for n in DAFTAR_TAHAP if n >= (pilihan.mulai or 1)]

    print(f"Server: {config.DB_SERVER} | Database: {config.DB_NAME}")
    conn = db.siapkan_database()
    log = Pencatat(conn)
    berhasil = True
    mulai = time.time()

    for nomor in nomor_tahap:
        judul, modul = DAFTAR_TAHAP[nomor]
        print(f"\n[{nomor}/{len(DAFTAR_TAHAP)}] {judul}")
        waktu_tahap = time.time()
        if modul.jalankan(conn, log) is False:
            berhasil = False
        print(f"  Selesai dalam {time.time() - waktu_tahap:.0f} detik")

    lokasi_log = log.simpan_csv()
    conn.close()
    print(f"\nTotal waktu {time.time() - mulai:.0f} detik. Log tersimpan di {lokasi_log}")
    if not berhasil:
        sys.exit("Ada pemeriksaan yang GAGAL. Lihat keterangan pada tahap 4.")
    print("Pipeline selesai.")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, RuntimeError, ValueError, pyodbc.Error) as galat:
        sys.exit(f"\nPipeline berhenti: {galat}")
