import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

ratios = pd.read_sql(
    """
    SELECT *
    FROM ratios_matrix
    """,
    conn
)

cagr = pd.read_sql(
    """
    SELECT *
    FROM cagr_metrics
    """,
    conn
)

cashflow = pd.read_sql(
    """
    SELECT *
    FROM cashflow_kpis
    """,
    conn
)

final_df = ratios.merge(
    cagr,
    on="company_id",
    how="left"
)

final_df = final_df.merge(
    cashflow,
    on=["company_id", "year"],
    how="left"
)
final_df = final_df.loc[
    :,
    ~final_df.columns.duplicated()
]

print(final_df.columns)

final_df.to_sql(
    "completed_financial_ratios",
    conn,
    if_exists="replace",
    index=False
)

print(
    "Rows:",
    len(final_df)
)

print(
    "Companies:",
    final_df["company_id"].nunique()
)