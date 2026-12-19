"""Tahap 3 - Pemodelan dan Load: data bersih menjadi skema bintang."""
import pandas as pd

from etl import db

TAHAP = "3. Data warehouse"

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


def buat_dim_date(df):
    """Satu baris per tanggal, dari tanggal pesan pertama sampai tanggal kirim terakhir."""
    tanggal = pd.Series(pd.date_range(df["order_date"].min().normalize(),
                                      df["ship_date"].max().normalize(), freq="D"))
    return pd.DataFrame({
        "date_key": tanggal.dt.strftime("%Y%m%d").astype(int),
        "full_date": tanggal.dt.date,
        "day_of_month": tanggal.dt.day,
        "day_of_week": tanggal.dt.dayofweek + 1,
        "day_name": tanggal.dt.dayofweek.map(lambda i: NAMA_HARI[i]),
        "week_of_year": tanggal.dt.isocalendar().week.astype(int),
        "month_number": tanggal.dt.month,
        "month_name": tanggal.dt.month.map(lambda i: NAMA_BULAN[i - 1]),
        "quarter": tanggal.dt.quarter,
        "year": tanggal.dt.year,
        "year_month": tanggal.dt.strftime("%Y-%m"),
    })


def buat_dimensi(df, nama_key, kolom):
    """Mengambil kombinasi unik dari beberapa kolom, lalu memberi surrogate key 1, 2, 3, ..."""
    dim = df[kolom].drop_duplicates().sort_values(kolom).reset_index(drop=True)
    dim.insert(0, nama_key, range(1, len(dim) + 1))
    return dim


def jalankan(conn, log):
    df = db.baca_tabel(conn, "SELECT * FROM stg.dataco_bersih ORDER BY order_item_id")
    for kolom in ["order_date", "ship_date"]:
        df[kolom] = pd.to_datetime(df[kolom])
    log.catat(TAHAP, "Dibaca dari stg.dataco_bersih", len(df))

    # ---- 1. Membentuk tabel dimensi ----
    kolom_customer = ["customer_id", "customer_segment", "customer_city", "customer_state", "customer_country"]
    kolom_product = ["product_id", "product_name", "product_price", "category_id", "category_name",
                     "department_id", "department_name"]
    kolom_geography = ["market", "order_region", "order_country", "order_state", "order_city"]
    kolom_shipping = ["days_scheduled", "shipping_mode"]
    kolom_status = ["payment_type", "order_status", "delivery_status"]

    dim_date = buat_dim_date(df)
    dim_customer = buat_dimensi(df, "customer_key", kolom_customer)
    dim_product = buat_dimensi(df, "product_key", kolom_product)
    dim_geography = buat_dimensi(df, "geography_key", kolom_geography)
    dim_shipping = buat_dimensi(df, "shipping_key", kolom_shipping)
    dim_status = buat_dimensi(df, "order_status_key", kolom_status)
    dim_status["is_canceled"] = (dim_status["delivery_status"] == "Shipping canceled").astype(int)

    # ---- 2. Membentuk tabel fakta: mengganti atribut dengan key dari dimensi ----
    fact = df
    for dim, kolom in [(dim_customer, kolom_customer), (dim_product, kolom_product),
                       (dim_geography, kolom_geography), (dim_shipping, kolom_shipping),
                       (dim_status, kolom_status)]:
        fact = fact.merge(dim, on=kolom, how="left", validate="many_to_one")

    fact["order_date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
    fact["ship_date_key"] = fact["ship_date"].dt.strftime("%Y%m%d").astype(int)
    fact["delay_days"] = fact["days_real"] - fact["days_scheduled"]
    fact = fact[[
        "order_item_id", "order_id", "order_date_key", "ship_date_key", "customer_key", "product_key",
        "geography_key", "shipping_key", "order_status_key", "quantity", "product_price", "sales",
        "discount", "discount_rate", "net_sales", "profit", "profit_ratio",
        "days_real", "days_scheduled", "delay_days", "is_late",
    ]]

    # ---- 3. Memuat ke SQL Server: dimensi lebih dulu, fakta terakhir ----
    db.jalankan_file_sql(conn, "04_skema_bintang.sql")
    daftar = [
        ("dw.dim_date", dim_date),
        ("dw.dim_customer", dim_customer.rename(columns={
            "customer_segment": "segment", "customer_city": "city",
            "customer_state": "state", "customer_country": "country"})),
        ("dw.dim_product", dim_product),
        ("dw.dim_geography", dim_geography.rename(columns={
            "order_city": "city", "order_state": "state",
            "order_country": "country", "order_region": "region"})),
        ("dw.dim_shipping", dim_shipping.rename(columns={"days_scheduled": "scheduled_days"})),
        ("dw.dim_order_status", dim_status),
        ("dw.fact_order_item", fact),
    ]
    for tabel, isi in daftar:
        log.catat(TAHAP, tabel, db.isi_tabel(conn, tabel, isi))

    db.jalankan_file_sql(conn, "05_view_kpi.sql")
