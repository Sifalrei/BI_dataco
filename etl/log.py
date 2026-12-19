"""Mencatat jumlah baris setiap tahap ke layar, tabel etl.log_pipeline, dan file CSV."""
import csv
from datetime import datetime

from etl import config


class Pencatat:
    def __init__(self, conn):
        self.conn = conn
        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.catatan = []

    def catat(self, tahap, objek, jumlah_baris, keterangan=""):
        waktu = datetime.now().replace(microsecond=0)
        self.conn.execute(
            "INSERT INTO etl.log_pipeline (run_id, waktu, tahap, objek, jumlah_baris, keterangan) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (self.run_id, waktu, tahap, objek, int(jumlah_baris), keterangan),
        )
        self.conn.commit()
        self.catatan.append([self.run_id, waktu, tahap, objek, int(jumlah_baris), keterangan])
        print(f"  {objek:<40} {int(jumlah_baris):>9,}  {keterangan}")

    def simpan_csv(self):
        config.FOLDER_OUTPUT.mkdir(exist_ok=True)
        lokasi = config.FOLDER_OUTPUT / f"log_{self.run_id}.csv"
        with open(lokasi, "w", newline="", encoding="utf-8-sig") as f:
            penulis = csv.writer(f)
            penulis.writerow(["run_id", "waktu", "tahap", "objek", "jumlah_baris", "keterangan"])
            penulis.writerows(self.catatan)
        return lokasi
