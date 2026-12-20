"""Tahap 6 - Klasifikasi: memprediksi risiko keterlambatan dengan Random Forest."""
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from etl import db
from etl.grafik import BIRU, TEKS_2, folder_gambar, simpan

TAHAP = "6. Klasifikasi"

# Fitur yang sudah diketahui pada saat pesanan dibuat.
# Tidak dipakai karena baru diketahui setelah barang dikirim (data leakage):
#   days_real, delay_days, delivery_status, ship_date, order_status
# Tidak dipakai karena isinya sama dengan shipping_mode: days_scheduled
FITUR_KATEGORI = ["shipping_mode", "market", "region", "department_name", "segment", "payment_type"]
FITUR_ANGKA = ["quantity", "hari_pesan", "bulan_pesan"]
FITUR = FITUR_KATEGORI + FITUR_ANGKA

KEDALAMAN_DIPAKAI = 10
PILIHAN_KEDALAMAN = [5, 8, 10, 12, None]

QUERY = """
SELECT f.order_id, f.is_late,
       sh.shipping_mode, g.market, g.region, p.department_name, c.segment, s.payment_type,
       f.quantity, d.day_of_week AS hari_pesan, d.month_number AS bulan_pesan
FROM dw.fact_order_item  AS f
JOIN dw.dim_shipping     AS sh ON sh.shipping_key = f.shipping_key
JOIN dw.dim_geography    AS g  ON g.geography_key = f.geography_key
JOIN dw.dim_product      AS p  ON p.product_key = f.product_key
JOIN dw.dim_customer     AS c  ON c.customer_key = f.customer_key
JOIN dw.dim_order_status AS s  ON s.order_status_key = f.order_status_key
JOIN dw.dim_date         AS d  ON d.date_key = f.order_date_key
WHERE s.is_canceled = 0
ORDER BY f.order_item_id
"""


def buat_model(kedalaman):
    """One-hot encoding untuk fitur kategori, lalu Random Forest."""
    encoding = ColumnTransformer(
        [("onehot", OneHotEncoder(handle_unknown="ignore"), FITUR_KATEGORI)],
        remainder="passthrough",
    )
    hutan = RandomForestClassifier(n_estimators=100, max_depth=kedalaman, random_state=42, n_jobs=-1)
    return Pipeline([("encoding", encoding), ("random_forest", hutan)])


def bagi_data(df):
    """Membagi 70% latih dan 30% uji per PESANAN.

    Semua item dalam satu pesanan memiliki status keterlambatan yang sama. Jika dibagi per
    item, item dari pesanan yang sama bisa masuk ke data latih dan data uji sekaligus.
    """
    pembagi = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=42)
    idx_latih, idx_uji = next(pembagi.split(df, groups=df["order_id"]))
    return df.iloc[idx_latih], df.iloc[idx_uji]


def grafik_importance(importance):
    d = importance.sort_values("penurunan_akurasi")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.barh(d["fitur"], d["penurunan_akurasi"] * 100, color=BIRU, height=0.55)
    for i, v in enumerate(d["penurunan_akurasi"] * 100):
        ax.text(max(v, 0) + 0.3, i, f"{round(v, 2) + 0.0:.2f}", va="center", fontsize=8.5, color=TEKS_2)
    ax.set_xlabel("Penurunan akurasi saat kolom diacak (poin persentase)")
    ax.set_title("Permutation importance model Random Forest")
    ax.grid(axis="y", visible=False)
    return simpan(fig, "gambar_8_feature_importance.png")


def grafik_confusion(cm):
    label = ["Tidak terlambat", "Terlambat"]
    fig, ax = plt.subplots(figsize=(4.8, 4))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}".replace(",", "."), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=11)
    ax.set_xticks([0, 1], label)
    ax.set_yticks([0, 1], label)
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    ax.set_title("Confusion matrix data uji")
    ax.grid(False)
    return simpan(fig, "gambar_9_confusion_matrix.png")


def jalankan(conn, log):
    df = db.baca_tabel(conn, QUERY)
    log.catat(TAHAP, "Data model (item tidak dibatalkan)", len(df))
    latih, uji = bagi_data(df)
    log.catat(TAHAP, "Data latih", len(latih), f"{latih['order_id'].nunique():,} pesanan")
    log.catat(TAHAP, "Data uji", len(uji), f"{uji['order_id'].nunique():,} pesanan")

    # 1. Membandingkan beberapa nilai max_depth untuk melihat overfitting.
    print("\n  Pemilihan max_depth (akurasi latih | uji):")
    hasil_kedalaman, model = [], None
    for kedalaman in PILIHAN_KEDALAMAN:
        m = buat_model(kedalaman).fit(latih[FITUR], latih["is_late"])
        akurasi_latih = accuracy_score(latih["is_late"], m.predict(latih[FITUR]))
        akurasi_uji = accuracy_score(uji["is_late"], m.predict(uji[FITUR]))
        nama = "tanpa batas" if kedalaman is None else str(kedalaman)
        hasil_kedalaman.append([nama, akurasi_latih, akurasi_uji])
        print(f"   max_depth {nama:<11}: {akurasi_latih:.2%} | {akurasi_uji:.2%}")
        if kedalaman == KEDALAMAN_DIPAKAI:
            model = m

    # 2. Evaluasi model terpilih pada data uji.
    prediksi = model.predict(uji[FITUR])
    cm = confusion_matrix(uji["is_late"], prediksi, labels=[0, 1])
    presisi, recall, f1, _ = precision_recall_fscore_support(uji["is_late"], prediksi, labels=[0, 1])
    # Pembanding 1: menebak semua item terlambat.
    baseline = uji["is_late"].mean()
    # Pembanding 2: aturan sederhana "terlambat jika First Class atau Second Class".
    aturan = uji["shipping_mode"].isin(["First Class", "Second Class"]).astype(int)
    evaluasi = pd.DataFrame([
        ["akurasi_latih", accuracy_score(latih["is_late"], model.predict(latih[FITUR]))],
        ["akurasi_uji", accuracy_score(uji["is_late"], prediksi)],
        ["akurasi_baseline_semua_terlambat", baseline],
        ["akurasi_aturan_mode_pengiriman", accuracy_score(uji["is_late"], aturan)],
        ["precision_terlambat", presisi[1]], ["recall_terlambat", recall[1]], ["f1_terlambat", f1[1]],
        ["precision_tidak_terlambat", presisi[0]], ["recall_tidak_terlambat", recall[0]],
        ["f1_tidak_terlambat", f1[0]],
        ["proporsi_terlambat_latih", latih["is_late"].mean()],
        ["proporsi_terlambat_uji", baseline],
    ], columns=["metrik", "nilai"])

    # 3. Permutation importance: isi satu kolom diacak, lalu dilihat penurunan akurasinya.
    pi = permutation_importance(model, uji[FITUR], uji["is_late"], scoring="accuracy",
                                n_repeats=5, random_state=42)
    importance = pd.DataFrame({"fitur": FITUR, "penurunan_akurasi": pi.importances_mean,
                               "simpangan_baku": pi.importances_std})
    label = {0: "Tidak terlambat", 1: "Terlambat"}
    tabel_cm = pd.DataFrame([[label[i], label[j], int(cm[i, j])] for i in range(2) for j in range(2)],
                            columns=["aktual", "prediksi", "jumlah"])
    tabel_kedalaman = pd.DataFrame(hasil_kedalaman, columns=["max_depth", "akurasi_latih", "akurasi_uji"])

    # 4. Menyimpan hasil ke SQL Server, CSV, dan grafik.
    db.jalankan_file_sql(conn, "08_tabel_model.sql")
    folder = folder_gambar()
    for tabel, isi in [("analitik.model_evaluasi", evaluasi),
                       ("analitik.model_confusion_matrix", tabel_cm),
                       ("analitik.model_feature_importance", importance),
                       ("analitik.model_pemilihan_kedalaman", tabel_kedalaman)]:
        log.catat(TAHAP, tabel, db.isi_tabel(conn, tabel, isi))
        isi.to_csv(folder / f"{tabel.split('.')[1]}.csv", index=False, encoding="utf-8-sig")
    grafik_importance(importance)
    grafik_confusion(cm)

    print("\n  Evaluasi model (max_depth = 10, data uji):")
    for b in evaluasi.itertuples():
        print(f"   {b.metrik:<34} {b.nilai:.4f}")
    print("\n  Permutation importance (penurunan akurasi):")
    for b in importance.sort_values("penurunan_akurasi", ascending=False).itertuples():
        print(f"   {b.fitur:<16} {b.penurunan_akurasi:.4f}")
