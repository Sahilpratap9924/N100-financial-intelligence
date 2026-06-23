import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql(
    """
    SELECT *
    FROM profitandloss
    """,
    conn
)

df = df.sort_values(
    ["company_id", "year"]
)

def calculate_cagr(
        start_value,
        end_value,
        years
):

    if pd.isna(start_value):
        return None

    if pd.isna(end_value):
        return None

    if start_value <= 0:
        return None

    if years <= 0:
        return None

    return (
        (
            end_value /
            start_value
        ) ** (1 / years) - 1
    ) * 100

def turnaround_flag(
        start_profit,
        end_profit
):

    if (
        start_profit < 0 and
        end_profit > 0
    ):
        return "Turnaround"

    return "Normal"

results = []

results = []

for company in df["company_id"].unique():

    company_df = (
        df[
            df["company_id"] == company
        ]
        .sort_values("year")
    )

    row = {
        "company_id": company
    }

    # Revenue CAGR
    if len(company_df) >= 4:
        row["revenue_cagr_3y"] = calculate_cagr(
            company_df.iloc[-4]["sales"],
            company_df.iloc[-1]["sales"],
            3
        )
    else:
        row["revenue_cagr_3y"] = None

    if len(company_df) >= 6:
        row["revenue_cagr_5y"] = calculate_cagr(
            company_df.iloc[-6]["sales"],
            company_df.iloc[-1]["sales"],
            5
        )
    else:
        row["revenue_cagr_5y"] = None

    if len(company_df) >= 11:
        row["revenue_cagr_10y"] = calculate_cagr(
            company_df.iloc[-11]["sales"],
            company_df.iloc[-1]["sales"],
            10
        )
    else:
        row["revenue_cagr_10y"] = None


    # PAT CAGR
    if len(company_df) >= 4:
        row["pat_cagr_3y"] = calculate_cagr(
            company_df.iloc[-4]["net_profit"],
            company_df.iloc[-1]["net_profit"],
            3
        )
    else:
        row["pat_cagr_3y"] = None

    if len(company_df) >= 6:
        row["pat_cagr_5y"] = calculate_cagr(
            company_df.iloc[-6]["net_profit"],
            company_df.iloc[-1]["net_profit"],
            5
        )
    else:
        row["pat_cagr_5y"] = None

    if len(company_df) >= 11:
        row["pat_cagr_10y"] = calculate_cagr(
            company_df.iloc[-11]["net_profit"],
            company_df.iloc[-1]["net_profit"],
            10
        )
    else:
        row["pat_cagr_10y"] = None


    # EPS CAGR
    if len(company_df) >= 4:
        row["eps_cagr_3y"] = calculate_cagr(
            company_df.iloc[-4]["eps"],
            company_df.iloc[-1]["eps"],
            3
        )
    else:
        row["eps_cagr_3y"] = None

    if len(company_df) >= 6:
        row["eps_cagr_5y"] = calculate_cagr(
            company_df.iloc[-6]["eps"],
            company_df.iloc[-1]["eps"],
            5
        )
    else:
        row["eps_cagr_5y"] = None

    if len(company_df) >= 11:
        row["eps_cagr_10y"] = calculate_cagr(
            company_df.iloc[-11]["eps"],
            company_df.iloc[-1]["eps"],
            10
        )
    else:
        row["eps_cagr_10y"] = None

    start_profit = (
    company_df.iloc[0]["net_profit"]
    )

    end_profit = (
        company_df.iloc[-1]["net_profit"]
    )

    row["turnaround_flag"] = (
        turnaround_flag(
            start_profit,
            end_profit
        )
    )


    results.append(row)

result_df = pd.DataFrame(results)

print(result_df.head())

result_df.to_sql(
    "cagr_metrics",
    conn,
    if_exists="replace",
    index=False
)

