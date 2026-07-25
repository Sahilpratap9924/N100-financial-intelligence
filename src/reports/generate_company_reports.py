import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output" / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql("SELECT * FROM companies", conn)

pros_cons = pd.read_csv(PROJECT_ROOT / "output" / "pros_cons_generated.csv")

cashflow = pd.read_excel(PROJECT_ROOT / "output" / "cashflow_intelligence.xlsx")

conn.close()
