
import sqlite3
import yaml
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT/"db"/"nifty100.db"
CONFIG_PATH = PROJECT_ROOT/"config"/"screener_config.yaml"

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)
    
conn = sqlite3.connect(DB_PATH)

ratios=pd.read_sql(
    "select * from completed_financial_ratios",
    conn
)


companies=pd.read_sql(
    "select * from companies",
    conn
)

sectors=pd.read_sql(
    "select * from sectors",
    conn
)

market = pd.read_sql(
    "select * from market_cap",
    conn
)

df=ratios.merge(
    companies,
    left_on="company_id",
    right_on="id",
    how="left"
)

df = df.merge(
    market,
    on=["company_id","year"],
    how="left"
)

df=df.merge(
    sectors,
    on="company_id",
    how="left"
)

financial = pd.read_sql(
    """
    SELECT
        company_id,
        year,
        dividend_payout_ratio_pct,
        earnings_per_share,
        book_value_per_share
    FROM financial_ratios
    """,
    conn
)

df = df.merge(
    financial,
    on=["company_id", "year"],
    how="left"
)

profit = pd.read_sql(
    """
    SELECT
        company_id,
        year,
        sales,
        net_profit
    FROM profitandloss
    """,
    conn
)

df = df.merge(
    profit,
    on=["company_id", "year"],
    how="left"
)


df["year_order"] = df["year"].replace("TTM","9999")

latest_df = (
    df
    .sort_values("year_order")
    .groupby("company_id")
    .tail(1)
    .drop(columns="year_order")
    .reset_index(drop=True)
)

def apply_filters(df,config):
    metrics=config["metrics"]
    filtered_df=df.copy()

    if metrics["roe_min"] is not None:
        filtered_df=filtered_df[
            filtered_df["roe"]>=metrics["roe_min"]
        ]

    if metrics["sales_min"] is not None:

        filtered_df = filtered_df[
            filtered_df["sales"]
            >= metrics["sales_min"]
        ]

    if metrics["debt_to_equity_max"] is not None:
        filtered_df = filtered_df[
            filtered_df["debt_to_equity"] <= metrics["debt_to_equity_max"]
        ]

    if metrics["free_cash_flow_min"] is not None:
        filtered_df=filtered_df[
            filtered_df["free_cash_flow"]>=metrics["free_cash_flow_min"]
        ]

    if metrics["revenue_cagr_5yr_min"] is not None:
        filtered_df=filtered_df[filtered_df["revenue_cagr_5y"]>=metrics["revenue_cagr_5yr_min"]]

    if metrics["pat_cagr_5yr_min"] is not None:
        filtered_df=filtered_df[
            filtered_df["pat_cagr_5y"]>=metrics["pat_cagr_5yr_min"]
        ]

    if metrics["opm_min"] is not None:
        filtered_df=filtered_df[
            filtered_df["opm"]>=metrics["opm_min"]
        ]

    if metrics["pe_max"] is not None:
        filtered_df=filtered_df[
            filtered_df["pe_ratio"]<=metrics["pe_max"]
        ]

    if metrics["pb_max"] is not None:

        filtered_df = filtered_df[
            filtered_df["pb_ratio"]
            <= metrics["pb_max"]
        ]

    if metrics["dividend_yield_min"] is not None:

        filtered_df = filtered_df[
            filtered_df["dividend_yield_pct"]
            >= metrics["dividend_yield_min"]
        ]

    if metrics["interest_coverage_min"] is not None:

        filtered_df = filtered_df[
            (
                filtered_df["interest_coverage"]
                >= metrics["interest_coverage_min"]
            )
            |
            (
                filtered_df["interest_coverage"].isna()
            )
        ]

    if metrics["market_cap_min"] is not None:

        filtered_df = filtered_df[
            filtered_df["market_cap_crore"]
            >= metrics["market_cap_min"]
        ]

    if metrics["eps_cagr_5yr_min"] is not None:

        filtered_df = filtered_df[
            filtered_df["eps_cagr_5y"]
            >= metrics["eps_cagr_5yr_min"]
        ]

    if metrics["asset_turnover_min"] is not None:

        filtered_df = filtered_df[
            filtered_df["asset_turnover"]
            >= metrics["asset_turnover_min"]
        ]

    return filtered_df.sort_values(
        "composite_quality_score",
        ascending=False
    )

def get_debt_declining_companies(df):

    declining = []

    for company in df["company_id"].unique():

        company_df = (
            df[df["company_id"] == company]
            .sort_values("year")
        )

        if len(company_df) < 2:
            continue

        latest = company_df.iloc[-1]["debt_to_equity"]
        previous = company_df.iloc[-2]["debt_to_equity"]

        if pd.notna(latest) and pd.notna(previous):

            if latest < previous:

                declining.append(company)

    return declining

companies = get_debt_declining_companies(df)

def main():
    config = load_config()
    result = apply_filters(
        latest_df,
        config
    )

    print(result.shape)

    print(result.head())


if __name__ == "__main__":
    main()
