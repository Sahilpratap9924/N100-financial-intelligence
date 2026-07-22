from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"


def load_database():

    conn = sqlite3.connect(DB_PATH)

    data = {

        "companies": pd.read_sql("SELECT * FROM companies", conn),

        "profit": pd.read_sql("SELECT * FROM profitandloss", conn),

        "balance": pd.read_sql("SELECT * FROM balancesheet", conn),

        "cashflow": pd.read_sql("SELECT * FROM cashflow", conn),

        "ratios": pd.read_sql(
            "SELECT * FROM completed_financial_ratios",
            conn,
        ),

    }

    conn.close()

    return data


def load_outputs():

    return {

        "pros_cons": pd.read_csv(
            PROJECT_ROOT / "output/pros_cons_generated.csv"
        ),

        "cashflow": pd.read_excel(
            PROJECT_ROOT / "output/cashflow_intelligence.xlsx"
        ),

    }
