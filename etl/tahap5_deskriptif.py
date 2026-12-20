"""Tahap 5 - Analisis deskriptif: menghitung view analitik, menyimpan CSV dan grafik.

Tahap ini juga membuat view analitik.vw_tableau_item, yaitu sumber data dashboard Tableau.
"""
from decimal import Decimal

import matplotlib.pyplot as plt

from etl import db
from etl.grafik import ABU, BIRU, ORANYE, TEKS_2, folder_gambar, format_ribuan, simpan

TAHAP = "5. Analisis deskriptif"

VIEW = [
    "vw_tren_bulanan", "vw_kinerja_mode", "vw_terlambat_dimensi", "vw_terlambat_mode_market",
    "vw_profit_dimensi", "vw_profit_produk", "vw_segmen_pelanggan",
]


def ke_angka(df):
    """Kolom DECIMAL dari SQL Server terbaca sebagai Decimal, diubah menjadi float."""
    for kolom in df.columns:
        if df[kolom].map(lambda v: isinstance(v, Decimal)).any():
            df[kolom] = df[kolom].astype(float)
    return df


def baca_semua_view(conn, log):
    hasil = {}
    folder = folder_gambar()
    for nama in VIEW:
        df = ke_angka(db.baca_tabel(conn, f"SELECT * FROM analitik.{nama}"))
        df.to_csv(folder / f"{nama}.csv", index=False, encoding="utf-8-sig")
        log.catat(TAHAP, f"analitik.{nama}", len(df))
        hasil[nama] = df
    return hasil


# ---------------------------------------------------------------------
# Grafik
# ---------------------------------------------------------------------
def tandai_penurunan_volume(ax, label, nilai):
    """Memberi catatan bahwa penurunan mulai Okt 2017 disebabkan jumlah data, bukan bisnis."""
    if "2017-10" not in label:
        return
    i = label.index("2017-10")
    puncak = nilai.max()
    ax.set_ylim(0, puncak * 1.5)
    ax.axvspan(i - 0.5, len(label) - 0.5, color="#f2f2f2", zorder=0)
    ax.text(i - 0.8, puncak * 1.22, "Volume data turun\nmulai Okt 2017", ha="right", va="center",
            fontsize=8, color=TEKS_2)


def grafik_tren_keterlambatan(tren):
    fig, (atas, bawah) = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True,
                                      gridspec_kw={"height_ratios": [2, 1]})
    x = range(len(tren))
    atas.plot(x, tren["persen_terlambat"], color=BIRU, linewidth=2, marker="o", markersize=3)
    atas.set_ylim(0, 100)
    atas.set_ylabel("Item terlambat (%)")
    atas.set_title("Tingkat keterlambatan per bulan")

    bawah.bar(x, tren["jumlah_item"], color=BIRU, width=0.7)
    bawah.set_ylabel("Jumlah item")
    bawah.set_title("Jumlah item per bulan")
    format_ribuan(bawah)
    bawah.grid(axis="x", visible=False)

    label = list(tren["bulan"])
    posisi = [i for i, b in enumerate(label) if b.endswith(("-01", "-07"))]
    bawah.set_xticks(posisi, [label[i] for i in posisi])
    tandai_penurunan_volume(bawah, label, tren["jumlah_item"])
    return simpan(fig, "gambar_1_tren_keterlambatan.png")


def grafik_mode(mode):
    mode = mode.sort_values("persen_terlambat")
    warna = [BIRU if m in ("First Class", "Second Class") else ABU for m in mode["shipping_mode"]]
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.barh(mode["shipping_mode"], mode["persen_terlambat"], color=warna, height=0.55)
    for i, baris in enumerate(mode.itertuples()):
        ax.text(baris.persen_terlambat + 1, i,
                f"{baris.persen_terlambat:.1f}%  (jadwal {baris.hari_jadwal} hari, aktual {baris.rata_hari_aktual:.2f} hari)",
                va="center", fontsize=8.5, color=TEKS_2)
    ax.set_xlim(0, 160)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Item terlambat (%)")
    ax.set_title("Tingkat keterlambatan per mode pengiriman")
    ax.grid(axis="y", visible=False)
    return simpan(fig, "gambar_2_mode_pengiriman.png")


def grafik_sebaran_dimensi(dimensi, mode):
    """Setiap titik adalah satu nilai dimensi. Makin lebar sebarannya, makin besar pengaruhnya."""
    urutan = ["Mode pengiriman", "Market", "Region", "Departemen", "Kategori", "Segmen", "Tipe pembayaran"]
    data = {"Mode pengiriman": mode["persen_terlambat"].tolist()}
    for nama in urutan[1:]:
        data[nama] = dimensi.loc[dimensi["dimensi"] == nama, "persen_terlambat"].tolist()

    fig, ax = plt.subplots(figsize=(8, 3.8))
    for i, nama in enumerate(urutan):
        y = len(urutan) - 1 - i
        nilai = data[nama]
        warna = BIRU if nama == "Mode pengiriman" else ABU
        ax.plot([min(nilai), max(nilai)], [y, y], color=warna, linewidth=2, zorder=1)
        ax.scatter(nilai, [y] * len(nilai), s=28, color=warna, edgecolor="white", linewidth=1, zorder=2)
        ax.text(101, y, f"{min(nilai):.1f}% – {max(nilai):.1f}%", va="center", fontsize=8.5, color=TEKS_2)
    ax.set_yticks(range(len(urutan)), urutan[::-1])
    ax.set_xlim(0, 120)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Item terlambat (%)")
    ax.set_title("Sebaran tingkat keterlambatan pada setiap dimensi")
    ax.grid(axis="y", visible=False)
    return simpan(fig, "gambar_3_sebaran_keterlambatan.png")


def grafik_tren_penjualan(tren):
    fig, (atas, bawah) = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
    x = range(len(tren))
    atas.plot(x, tren["net_sales"], color=BIRU, linewidth=2)
    atas.set_title("Penjualan bersih per bulan ($)")
    format_ribuan(atas, awalan="$")
    atas.set_ylim(0, None)
    bawah.plot(x, tren["profit"], color=BIRU, linewidth=2)
    bawah.set_title("Profit per bulan ($)")
    format_ribuan(bawah, awalan="$")
    label = list(tren["bulan"])
    tandai_penurunan_volume(atas, label, tren["net_sales"])
    tandai_penurunan_volume(bawah, label, tren["profit"])
    posisi = [i for i, b in enumerate(label) if b.endswith(("-01", "-07"))]
    bawah.set_xticks(posisi, [label[i] for i in posisi])
    return simpan(fig, "gambar_4_tren_penjualan_profit.png")


def grafik_departemen(profit_dimensi):
    dep = profit_dimensi[profit_dimensi["dimensi"] == "Departemen"].sort_values("profit")
    fig, (kiri, kanan) = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    kiri.barh(dep["nilai"], dep["profit"], color=BIRU, height=0.6)
    kiri.set_title("Total profit ($)")
    format_ribuan(kiri, sumbu="x", awalan="$")
    kiri.tick_params(axis="x", labelrotation=30)
    kanan.barh(dep["nilai"], dep["margin_persen"], color=BIRU, height=0.6)
    kanan.set_title("Profit margin (%)")
    for i, v in enumerate(dep["margin_persen"]):
        kanan.text(v + 0.2, i, f"{v:.1f}%", va="center", fontsize=8.5, color=TEKS_2)
    kanan.set_xlim(0, dep["margin_persen"].max() * 1.25)
    for ax in (kiri, kanan):
        ax.grid(axis="y", visible=False)
    return simpan(fig, "gambar_5_profit_departemen.png")


def grafik_pareto(produk):
    produk = produk.sort_values("peringkat_profit")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(produk["peringkat_profit"], produk["persen_kumulatif_profit"], color=BIRU, linewidth=2)
    ax.axhline(80, color=ORANYE, linewidth=1, linestyle="--")
    n80 = int((produk["persen_kumulatif_profit"] < 80).sum()) + 1
    ax.annotate(f"{n80} dari {len(produk)} produk\nmenghasilkan 80% profit",
                xy=(n80, 80), xytext=(n80 + 12, 55), fontsize=9, color=TEKS_2,
                arrowprops={"arrowstyle": "-", "color": TEKS_2, "linewidth": 0.8})
    ax.set_xlabel("Peringkat produk berdasarkan profit")
    ax.set_ylabel("Profit kumulatif (%)")
    ax.set_title("Analisis Pareto profit per produk")
    return simpan(fig, "gambar_6_pareto_produk.png"), n80


def grafik_market_segmen(profit_dimensi):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, nama in zip(axes, ["Market", "Segmen"]):
        d = profit_dimensi[profit_dimensi["dimensi"] == nama].sort_values("margin_persen")
        ax.barh(d["nilai"], d["margin_persen"], color=BIRU, height=0.55)
        for i, v in enumerate(d["margin_persen"]):
            ax.text(v + 0.2, i, f"{v:.2f}%", va="center", fontsize=8.5, color=TEKS_2)
        ax.set_xlim(0, d["margin_persen"].max() * 1.25)
        ax.set_title(f"Profit margin per {nama.lower()} (%)")
        ax.grid(axis="y", visible=False)
    return simpan(fig, "gambar_7_margin_market_segmen.png")


# ---------------------------------------------------------------------
def tampilkan_ringkasan(h, n80):
    mode = h["vw_kinerja_mode"].sort_values("persen_terlambat", ascending=False)
    dim = h["vw_terlambat_dimensi"]
    prof = h["vw_profit_dimensi"]
    print("\n  Ringkasan temuan:")
    for b in mode.itertuples():
        print(f"   - {b.shipping_mode:<15} terlambat {b.persen_terlambat:5.1f}%, "
              f"jadwal {b.hari_jadwal} hari, aktual {b.rata_hari_aktual:.2f} hari")
    for nama in ["Market", "Region", "Departemen", "Segmen"]:
        d = dim[dim["dimensi"] == nama]["persen_terlambat"]
        print(f"   - Keterlambatan per {nama.lower():<10}: {d.min():.1f}% - {d.max():.1f}%")
    dep = prof[prof["dimensi"] == "Departemen"].sort_values("profit", ascending=False)
    print(f"   - Profit terbesar: {dep.iloc[0]['nilai']} (${dep.iloc[0]['profit']:,.0f})")
    for nama in ["Market", "Segmen"]:
        d = prof[prof["dimensi"] == nama]
        print(f"   - Margin per {nama.lower():<7}: {d['margin_persen'].min():.2f}% - {d['margin_persen'].max():.2f}%")
    print(f"   - {n80} dari {len(h['vw_profit_produk'])} produk menghasilkan 80% profit")


def jalankan(conn, log):
    db.jalankan_file_sql(conn, "07_view_analitik.sql")
    h = baca_semua_view(conn, log)
    log.catat(TAHAP, "analitik.vw_tableau_item", db.hitung_baris(conn, "analitik.vw_tableau_item"),
              "sumber data dashboard Tableau")

    tren = h["vw_tren_bulanan"].sort_values("bulan").reset_index(drop=True)
    grafik_tren_keterlambatan(tren)
    grafik_mode(h["vw_kinerja_mode"])
    grafik_sebaran_dimensi(h["vw_terlambat_dimensi"], h["vw_kinerja_mode"])
    grafik_tren_penjualan(tren)
    grafik_departemen(h["vw_profit_dimensi"])
    _, n80 = grafik_pareto(h["vw_profit_produk"])
    grafik_market_segmen(h["vw_profit_dimensi"])
    log.catat(TAHAP, "Grafik disimpan di output/analitik", 7)
    tampilkan_ringkasan(h, n80)
