"""Membaca pengaturan dari file .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

FOLDER_PROYEK = Path(__file__).resolve().parent.parent
load_dotenv(FOLDER_PROYEK / ".env")

DB_SERVER = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")
DB_NAME = os.getenv("DB_NAME", "DataCoDW")
DB_AUTH = os.getenv("DB_AUTH", "windows").lower()
DB_USER = os.getenv("DB_USER", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_FAST = os.getenv("DB_FAST", "1") == "1"

CSV_PATH = FOLDER_PROYEK / os.getenv("CSV_PATH", "data/DataCoSupplyChainDataset.csv")
FOLDER_SQL = FOLDER_PROYEK / "sql"
FOLDER_OUTPUT = FOLDER_PROYEK / "output"
