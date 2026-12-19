"""Menjalankan pipeline BI DataCo dari data mentah sampai data warehouse.

Seluruh tahap      : python run_pipeline.py
Satu tahap saja    : python run_pipeline.py --tahap 3
"""
import argparse
import sys
import time

import pyodbc

from etl import config, db, tahap1_extract, tahap2_bersih, tahap3_dw, tahap4_validasi
from etl.log import Pencatat

DAFTAR_TAHAP = {
    1: ("Extract: CSV ke staging mentah", tahap1_extract),
    2: ("Transform: pembersihan data", tahap2_bersih),
    3: ("Transform dan load: skema bintang", tahap3_dw),
    4: ("Validasi jumlah baris dan KPI", tahap4_validasi),
}


def main():
    parser = argparse.ArgumentParser(description="Pipeline BI DataCo Supply Chain")
    parser.add_argument("--tahap", type=int, choices=DAFTAR_TAHAP, help="jalankan satu tahap saja (1-4)")
    pilihan = parser.parse_args()
    nomor_tahap = [pilihan.tahap] if pilihan.tahap else list(DAFTAR_TAHAP)

    print(f"Server: {config.DB_SERVER} | Database: {config.DB_NAME}")
    conn = db.siapkan_database()
    log = Pencatat(conn)
    berhasil = True
    mulai = time.time()

    for nomor in nomor_tahap:
        judul, modul = DAFTAR_TAHAP[nomor]
        print(f"\n[{nomor}/4] {judul}")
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
