"""Tahap 4 - Validasi: mencocokkan jumlah baris, total uang, dan KPI."""
from etl import config, db

TAHAP = "4. Validasi"

# Nilai KPI yang tertulis di proposal (Tabel 5.1 dan 5.2).
KPI_PROPOSAL = {
    "A1": 57.3, "A2": 42.7, "A3": 0.57, "A4": 3.50, "A5": 4.3,
    "B1": 33054402, "B2": 3966903, "B3": 12.0, "B4": 502.71, "B5": 18.7, "B6": 57.0,
}
# Selisih yang masih dianggap wajar karena pembulatan.
TOLERANSI = {"A3": 0.005, "A4": 0.005, "B1": 1, "B2": 1, "B4": 0.005}


def jalankan(conn, log):
    gagal = 0

    def periksa(nama, lolos, rincian):
        nonlocal gagal
        gagal += 0 if lolos else 1
        print(f"  [{'OK' if lolos else 'GAGAL'}] {nama}: {rincian}")

    # 1. Jumlah baris harus sama dari staging sampai tabel fakta.
    mentah = db.hitung_baris(conn, "stg.dataco_mentah")
    bersih = db.hitung_baris(conn, "stg.dataco_bersih")
    fakta = db.hitung_baris(conn, "dw.fact_order_item")
    periksa("Jumlah baris", mentah == bersih == fakta, f"mentah {mentah:,} | bersih {bersih:,} | fakta {fakta:,}")
    periksa("Minimal 100.000 baris fakta", fakta >= 100_000, f"{fakta:,}")

    # 2. Total uang di tabel fakta harus sama dengan data bersih.
    for kolom in ["sales", "net_sales", "profit"]:
        a = conn.execute(f"SELECT SUM({kolom}) FROM stg.dataco_bersih").fetchone()[0]
        b = conn.execute(f"SELECT SUM({kolom}) FROM dw.fact_order_item").fetchone()[0]
        periksa(f"Total {kolom}", abs(a - b) < 0.005, f"bersih {a:,.2f} | fakta {b:,.2f}")

    # 3. KPI dari data warehouse dibandingkan dengan proposal.
    kpi = db.baca_tabel(conn, "SELECT kode, kpi, nilai FROM dw.vw_kpi ORDER BY kode")
    for baris in kpi.itertuples():
        target = KPI_PROPOSAL[baris.kode]
        selisih = abs(float(baris.nilai) - target)
        periksa(f"{baris.kode} {baris.kpi}", selisih <= TOLERANSI.get(baris.kode, 0.05),
                f"{float(baris.nilai):,.2f} | proposal {target:,}")
    config.FOLDER_OUTPUT.mkdir(exist_ok=True)
    kpi.to_csv(config.FOLDER_OUTPUT / "kpi.csv", index=False, encoding="utf-8-sig")

    log.catat(TAHAP, "Pemeriksaan yang gagal", gagal)
    return gagal == 0
