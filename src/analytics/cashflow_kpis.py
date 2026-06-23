import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

pl = pd.read_sql(
    "SELECT * FROM profitandloss",
    conn
)

cf = pd.read_sql(
    "SELECT * FROM cashflow",
    conn
)
df = pl.merge(
    cf,
    on=["company_id", "year"],
    how="inner"
)
df["free_cash_flow"] = (
    df["operating_activity"] +
    df["investing_activity"]
)

def safe_divide(a, b):

    if pd.isna(a):
        return None

    if pd.isna(b):
        return None

    if b == 0:
        return None

    return a / b

df["cfo_quality_score"] = [

    safe_divide(cfo, profit)

    for cfo, profit in zip(
        df["operating_activity"],
        df["net_profit"]
    )
]

def quality_rating(score):

    if score is None:
        return None

    if score > 1.2:
        return "Excellent"

    if score >= 1:
        return "Good"

    if score >= 0.8:
        return "Average"

    return "Weak"

df["cfo_quality_rating"] = (
    df["cfo_quality_score"]
    .apply(quality_rating)
)

df["capex_intensity"] = [

    safe_divide(
        abs(inv),
        cfo
    )

    for inv, cfo in zip(
        df["investing_activity"],
        df["operating_activity"]
    )
]

df["fcf_conversion"] = [

    safe_divide(
        fcf,
        profit
    )

    for fcf, profit in zip(
        df["free_cash_flow"],
        df["net_profit"]
    )
]

def classify_capital_pattern(row):

    fcf = row["free_cash_flow"]

    if pd.isna(fcf):
        return "Unknown"

    if fcf > 50000:
        return "Cash Hoarder"

    if fcf > 10000:
        return "Balanced"

    if fcf > 0:
        return "Growth Heavy"

    return "Aggressive Expansion"

df["capital_allocation_pattern"] = (
    df.apply(
        classify_capital_pattern,
        axis=1
    )
)

result = df[
    [
        "company_id",
        "year",

        "free_cash_flow",

        "cfo_quality_score",
        "cfo_quality_rating",

        "capex_intensity",

        "fcf_conversion",

        "capital_allocation_pattern"
    ]
]

result.to_sql(
    "cashflow_kpis",
    conn,
    if_exists="replace",
    index=False
)

print(
    result.head()
)