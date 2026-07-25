import sqlite3
import time
from pathlib import Path

from fastapi import APIRouter

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

START_TIME = time.time()


def get_table_counts():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    tables = [
        "companies",
        "profitandloss",
        "balancesheet",
        "cashflow",
        "completed_financial_ratios",
        "sectors",
        "peer_groups",
        "documents",
        "validation_failures",
        "market_cap",
    ]

    counts = {}

    for table in tables:

        try:

            cursor.execute(f"SELECT COUNT(*) FROM {table}")

            counts[table] = cursor.fetchone()[0]

        except sqlite3.Error:
            counts[table] = None

    conn.close()

    return counts


@router.get("/health")
def health():

    return {
        "status": "ok",
        "db_row_counts": get_table_counts(),
        "uptime_seconds": round(
            time.time() - START_TIME,
            2,
        ),
        "version": "1.0.0",
    }
