import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

pl = pd.read_sql(
    "SELECT * FROM profitandloss",
    conn
)

bs = pd.read_sql(
    "SELECT * FROM balancesheet",
    conn
)

cf = pd.read_sql(
    "SELECT * FROM cashflow",
    conn
)

df = pl.merge(
    bs,
    on=["company_id", "year"],
    how="inner"
)

df = df.merge(
    cf,
    on=["company_id", "year"],
    how="inner"
)

def safe_divide(a, b):

    if pd.isna(a):
        return None

    if pd.isna(b):
        return None

    if b <= 0:
        return None

    return a / b

banks = [
    "SBIN",
    "HDFCBANK",
    "AXISBANK",
    "KOTAKBANK",
    "PNB",
    "CANBK",
    "BANKBARODA",
    "INDUSINDBK"
]

equity = (
    df["equity_capital"] +
    df["reserves"]
)

ebit = (
    df["operating_profit"] -
    df["depreciation"]
)

capital_employed = (
    equity +
    df["borrowings"]
)

df["opm"] = [

    safe_divide(op, sales) * 100

    if safe_divide(op, sales) is not None

    else None

    for op, sales in zip(
        df["operating_profit"],
        df["sales"]
    )
]

df["net_profit_margin"] = [

    safe_divide(npat, sales) * 100

    if safe_divide(npat, sales) is not None

    else None

    for npat, sales in zip(
        df["net_profit"],
        df["sales"]
    )
]

df["roe"] = [

    safe_divide(profit, eq) * 100

    if safe_divide(profit, eq) is not None

    else None

    for profit, eq in zip(
        df["net_profit"],
        equity
    )
]

df["roce"] = [

    safe_divide(e, ce) * 100

    if safe_divide(e, ce) is not None

    else None

    for e, ce in zip(
        ebit,
        capital_employed
    )
]

df["debt_to_equity"] = [

    None

    if company in banks

    else (

        safe_divide(borrowings, eq)

    )

    for company, borrowings, eq in zip(
        df["company_id"],
        df["borrowings"],
        equity
    )
]

df["interest_coverage"] = [

    safe_divide(e, interest)

    for e, interest in zip(
        ebit,
        df["interest"]
    )
]

df["asset_turnover"] = [

    safe_divide(sales, assets)

    for sales, assets in zip(
        df["sales"],
        df["total_assets"]
    )
]

df.replace(
    [np.inf, -np.inf],
    None,
    inplace=True
)

result = df[
    [
        "company_id",
        "year",
        "opm",
        "net_profit_margin",
        "roe",
        "roce",
        "debt_to_equity",
        "interest_coverage",
        "asset_turnover"
    ]
]

result.to_sql(
    "ratios_matrix",
    conn,
    if_exists="replace",
    index=False
)

print(
    result[
        result["company_id"] == "HDFCBANK"
    ][
        [
            "company_id",
            "year",
            "debt_to_equity"
        ]
    ].head()
)

print(
    result[
        result["company_id"] == "HDFCBANK"
    ][
        [
            "company_id",
            "year",
            "debt_to_equity"
        ]
    ].head()
)

