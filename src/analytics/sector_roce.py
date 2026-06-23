import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

ratios = pd.read_sql(
    """
    SELECT company_id,
           year,
           roce
    FROM completed_financial_ratios
    """,
    conn
)

companies = pd.read_sql(
    """
    SELECT id,
           company_name,
           roce_percentage
    FROM companies
    """,
    conn
)

sectors = pd.read_sql(
    """
    SELECT company_id,
           broad_sector
    FROM sectors
    """,
    conn
)

df = ratios.merge(
    companies,
    left_on="company_id",
    right_on="id",
    how="left"
)

df = df.merge(
    sectors,
    on="company_id",
    how="left"
)

financial_companies = [

    "HDFCBANK",
    "AXISBANK",
    "ICICIBANK",
    "KOTAKBANK",
    "SBIN",
    "PNB",
    "BANKBARODA",
    "INDUSINDBK",
    "CANBK",

    "BAJFINANCE",
    "BAJAJFINSV",
    "CHOLAFIN",
    "SHRIRAMFIN",
    "PFC",
    "RECLTD",
    "IRFC",
    "LICI",
    "SBILIFE",
    "HDFCLIFE",
    "ICICIPRULI",
    "ICICIGI"
]

def adjusted_roce(row):

    if row["company_id"] in financial_companies:

        # use source ROCE directly
        return row["roce_percentage"]

    return row["roce"]

df["adjusted_roce"] = (
    df.apply(
        adjusted_roce,
        axis=1
    )
)

df["roce_difference"] = (
    abs(
        df["adjusted_roce"]
        -
        df["roce_percentage"]
    )
)

def anomaly_flag(diff):

    if pd.isna(diff):
        return "Missing"

    if diff > 20:
        return "High Difference"

    if diff > 10:
        return "Moderate Difference"

    return "OK"

df["anomaly_status"] = (
    df["roce_difference"]
    .apply(anomaly_flag)
)

notes = df[
    df["anomaly_status"] != "OK"
]

notes = notes[
    [
        "company_id",
        "company_name",
        "year",

        "roce",
        "roce_percentage",
        "adjusted_roce",

        "roce_difference",
        "anomaly_status"
    ]
]

output_dir = PROJECT_ROOT / "output"
output_dir.mkdir(parents=True, exist_ok=True)
output_path = output_dir / "sector_roce_notes.csv"

notes.to_csv(
    output_path,
    index=False
)

print(
    "Total anomalies:",
    len(notes)
)

print(
    notes.head()
)