"""Tahap 2 - Transform (pembersihan): staging mentah menjadi data bersih."""
from decimal import Decimal
from pathlib import Path

import pandas as pd

from etl import db

TAHAP = "2. Pembersihan"

# Nama kolom asli -> nama kolom baru. Kolom yang tidak ada di daftar ini dibuang, yaitu:
# - kolom duplikat     : Benefit per order, Sales per customer, Product Category Id,
#                        Order Customer Id, Order Item Cardprod Id, Order Item Product Price
# - tidak informatif   : Product Description, Product Status, Product Image, Order Zipcode
# - tidak dipakai      : Latitude, Longitude, Customer Zipcode
NAMA_KOLOM = {
    "Order Item Id": "order_item_id",
    "Order Id": "order_id",
    "order date (DateOrders)": "order_date",
    "shipping date (DateOrders)": "ship_date",
    "Type": "payment_type",
    "Order Status": "order_status",
    "Delivery Status": "delivery_status",
    "Shipping Mode": "shipping_mode",
    "Days for shipping (real)": "days_real",
    "Days for shipment (scheduled)": "days_scheduled",
    "Late_delivery_risk": "is_late",
    "Customer Id": "customer_id",
    "Customer Segment": "customer_segment",
    "Customer City": "customer_city",
    "Customer State": "customer_state",
    "Customer Country": "customer_country",
    "Product Card Id": "product_id",
    "Product Name": "product_name",
    "Product Price": "product_price",
    "Category Id": "category_id",
    "Category Name": "category_name",
    "Department Id": "department_id",
    "Department Name": "department_name",
    "Order City": "order_city",
    "Order State": "order_state",
    "Order Country": "order_country",
    "Order Region": "order_region",
    "Market": "market",
    "Order Item Quantity": "quantity",
    "Sales": "sales",
    "Order Item Discount": "discount",
    "Order Item Discount Rate": "discount_rate",
    "Order Item Total": "net_sales",
    "Order Profit Per Order": "profit",        # isinya profit per item, bukan per pesanan
    "Order Item Profit Ratio": "profit_ratio",
}

# Pasangan kolom yang isinya harus sama. Kolom kedua dibuang.
KOLOM_DUPLIKAT = [
    ("Order Profit Per Order", "Benefit per order"),
    ("Order Item Total", "Sales per customer"),
    ("Category Id", "Product Category Id"),
    ("Customer Id", "Order Customer Id"),
    ("Product Card Id", "Order Item Cardprod Id"),
    ("Product Price", "Order Item Product Price"),
]

KOLOM_BULAT = [
    "order_item_id", "order_id", "days_real", "days_scheduled", "is_late",
    "customer_id", "product_id", "category_id", "department_id", "quantity",
]
KOLOM_DESIMAL = [
    "product_price", "sales", "discount", "discount_rate",
    "net_sales", "profit", "profit_ratio",
]
KOLOM_TANGGAL = ["order_date", "ship_date"]


def periksa_kolom_duplikat(mentah):
    """Memastikan kolom yang akan dibuang memang sama dengan pasangannya."""
    for dipakai, dibuang in KOLOM_DUPLIKAT:
        if not mentah[dipakai].equals(mentah[dibuang]):
            raise ValueError(f"Kolom '{dibuang}' ternyata berbeda dengan '{dipakai}'.")


def rapikan_spasi(df, kolom_teks):
    """Menghapus spasi di awal/akhir dan mengubah spasi ganda menjadi satu spasi."""
    berubah = pd.Series(False, index=df.index)
    for kolom in kolom_teks:
        rapi = df[kolom].str.replace(r"\s+", " ", regex=True).str.strip()
        berubah |= rapi != df[kolom]
        df[kolom] = rapi
    return int(berubah.sum())


def perbaiki_alamat_bergeser(df, kode_pos):
    """Memperbaiki baris yang kolom alamatnya bergeser.

    Pada baris ini customer_state berisi kode pos dan customer_city berisi kode
    negara bagian. Nama kota dicari dari pelanggan lain dengan kode pos yang sama.
    """
    salah = df["customer_state"].str.fullmatch(r"\d{5}")
    kota_per_kode_pos = (
        df.loc[~salah].groupby(kode_pos[~salah])["customer_city"].agg(lambda s: s.mode().iloc[0])
    )
    kota = df.loc[salah, "customer_state"].map(kota_per_kode_pos).fillna("Unknown")
    df.loc[salah, "customer_state"] = df.loc[salah, "customer_city"]
    df.loc[salah, "customer_city"] = kota
    return int(salah.sum())


def terjemahkan_negara(df):
    """Mengubah nama negara dari bahasa Spanyol ke bahasa Inggris."""
    kamus = pd.read_csv(Path(__file__).with_name("nama_negara.csv"), encoding="utf-8")
    kamus = dict(zip(kamus["nama_asli"], kamus["nama_inggris"]))
    berubah = pd.Series(False, index=df.index)
    for kolom in ["order_country", "customer_country"]:
        hasil = df[kolom].map(kamus)
        if hasil.isna().any():
            raise ValueError(f"Negara belum ada di kamus: {df.loc[hasil.isna(), kolom].unique()}")
        berubah |= hasil != df[kolom]
        df[kolom] = hasil
    return int(berubah.sum())


def ubah_tipe_data(df):
    for kolom in KOLOM_BULAT:
        df[kolom] = df[kolom].astype(int)
    for kolom in KOLOM_TANGGAL:
        df[kolom] = pd.to_datetime(df[kolom], format="%m/%d/%Y %H:%M")
    # Nilai uang di CSV berbentuk 314.6400146, jadi dibulatkan menjadi 2 angka desimal.
    for kolom in KOLOM_DESIMAL:
        df[kolom] = df[kolom].astype(float).map(lambda x: Decimal(f"{x:.2f}"))


def buang_baris_tidak_valid(df):
    """Membuang baris yang melanggar aturan dasar. Pada dataset ini hasilnya 0 baris."""
    valid = (
        (df["quantity"] > 0)
        & (df["net_sales"] > 0)
        & (df["ship_date"] >= df["order_date"])
        & df["is_late"].isin([0, 1])
    )
    return df[valid], int((~valid).sum())


def jalankan(conn, log):
    mentah = db.baca_tabel(conn, "SELECT * FROM stg.dataco_mentah ORDER BY no_baris")
    log.catat(TAHAP, "Dibaca dari stg.dataco_mentah", len(mentah))

    periksa_kolom_duplikat(mentah)
    kode_pos = mentah["Customer Zipcode"]
    df = mentah[list(NAMA_KOLOM)].rename(columns=NAMA_KOLOM)

    if df.isna().any().any():
        raise ValueError(f"Ada nilai kosong pada kolom: {list(df.columns[df.isna().any()])}")

    jumlah_awal = len(df)
    df = df.drop_duplicates(subset="order_item_id")
    log.catat(TAHAP, "Aturan: baris duplikat dibuang", jumlah_awal - len(df))

    kolom_teks = [k for k in df.columns if k not in KOLOM_BULAT + KOLOM_DESIMAL + KOLOM_TANGGAL]
    log.catat(TAHAP, "Aturan: spasi berlebih dirapikan", rapikan_spasi(df, kolom_teks), "baris berubah")
    log.catat(TAHAP, "Aturan: alamat bergeser diperbaiki", perbaiki_alamat_bergeser(df, kode_pos), "baris berubah")
    log.catat(TAHAP, "Aturan: nama negara diterjemahkan", terjemahkan_negara(df), "baris berubah")

    ubah_tipe_data(df)
    df, jumlah_dibuang = buang_baris_tidak_valid(df)
    log.catat(TAHAP, "Aturan: baris tidak valid dibuang", jumlah_dibuang)

    db.jalankan_file_sql(conn, "03_staging_bersih.sql")
    jumlah = db.isi_tabel(conn, "stg.dataco_bersih", df)
    log.catat(TAHAP, "stg.dataco_bersih", jumlah, f"{df.shape[1]} kolom")
