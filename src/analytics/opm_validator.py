import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"
OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_PATH = OUTPUT_DIR / "opm_validation.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

computed = pd.read_sql(
    """
    SELECT
        company_id,
        year,
        opm
    FROM completed_financial_ratios
    """,
    conn
)

pl = pd.read_sql(
    """
    SELECT *
    FROM profitandloss
    """,
    conn
)

df = computed.merge(
    pl,
    on=["company_id", "year"],
    how="inner"
)

df["difference"] = (
    abs(
        df["opm"] -
        df["opm_percentage"]
    )
)

df["status"] = (
    df["difference"]
    .apply(
        lambda x:
        "Mismatch"
        if x > 1
        else "OK"
    )
)

mismatch = df[
    df["status"] == "Mismatch"
]

mismatch[
    [
        "company_id",
        "year",
        "opm",
        "opm_percentage",
        "difference"
    ]
].to_csv(
    OUTPUT_PATH,
    index=False
)