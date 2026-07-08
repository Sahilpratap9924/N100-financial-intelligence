try:
    from .engine import apply_filters, latest_df
    from .engine import get_debt_declining_companies, df
except ImportError:
    from engine import apply_filters, latest_df
    from engine import get_debt_declining_companies, df

import pandas as pd
from pathlib import Path

def quality_compounder():

    config = {
        "metrics": {

            "roe_min": 15,

            "debt_to_equity_max": 1,

            "free_cash_flow_min": 0,

            "revenue_cagr_5yr_min": 10,

            "pat_cagr_5yr_min": None,

            "opm_min": None,

            "pe_max": None,

            "pb_max": None,

            "dividend_yield_min": None,

            "interest_coverage_min": None,

            "market_cap_min": None,

            "net_profit_min": None,

            "eps_cagr_5yr_min": None,

            "asset_turnover_min": None,

            "sales_min": None
        }
    }

    return apply_filters(latest_df, config)

def value_pick():

    config = {
        "metrics": {

            "roe_min": None,

            "debt_to_equity_max": 2,

            "free_cash_flow_min": None,

            "revenue_cagr_5yr_min": None,

            "pat_cagr_5yr_min": None,

            "opm_min": None,

            "pe_max": 20,

            "pb_max": 5,

            "dividend_yield_min": 1,

            "interest_coverage_min": None,

            "market_cap_min": None,

            "net_profit_min": None,

            "eps_cagr_5yr_min": None,

            "asset_turnover_min": None,

            "sales_min": None
        }
    }

    return apply_filters(latest_df, config)

def growth_accelerator():

    config = {
        "metrics": {

            "roe_min": None,

            "debt_to_equity_max": 2,

            "free_cash_flow_min": None,

            "revenue_cagr_5yr_min": 15,

            "pat_cagr_5yr_min": 20,

            "opm_min": None,

            "pe_max": None,

            "pb_max": None,

            "dividend_yield_min": None,

            "interest_coverage_min": None,

            "market_cap_min": None,

            "net_profit_min": None,

            "eps_cagr_5yr_min": None,

            "asset_turnover_min": None,

            "sales_min": None
        }
    }

    return apply_filters(latest_df, config)

def dividend_champion():

    config = {
        "metrics": {

            "roe_min": None,

            "debt_to_equity_max": None,

            "free_cash_flow_min": 0,

            "revenue_cagr_5yr_min": None,

            "pat_cagr_5yr_min": None,

            "opm_min": None,

            "pe_max": None,

            "pb_max": None,

            "dividend_yield_min": 2,

            "interest_coverage_min": None,

            "market_cap_min": None,

            "net_profit_min": None,

            "eps_cagr_5yr_min": None,

            "asset_turnover_min": None,

            "sales_min": None
        }
    }

    result = apply_filters(latest_df, config)

    result = result[
        result["dividend_payout_ratio_pct"] < 80
    ]

    return result

def debt_free_blue_chip():

    config = {
        "metrics": {

            "roe_min": 12,

            "debt_to_equity_max": 0,

            "free_cash_flow_min": None,

            "revenue_cagr_5yr_min": None,

            "pat_cagr_5yr_min": None,

            "opm_min": None,

            "pe_max": None,

            "pb_max": None,

            "dividend_yield_min": None,

            "interest_coverage_min": None,

            "market_cap_min": None,

            "net_profit_min": None,

            "eps_cagr_5yr_min": None,

            "asset_turnover_min": None,

            "sales_min": None
        }
    }

    result = apply_filters(latest_df, config)
    result = result[
    result["sales"] >= 5000
    ]

    return result

def turnaround_watch():

    config = {
        "metrics": {
            "roe_min": None,
            "debt_to_equity_max": None,
            "free_cash_flow_min": 0,
            "revenue_cagr_5yr_min": None,
            "pat_cagr_5yr_min": None,
            "opm_min": None,
            "pe_max": None,
            "pb_max": None,
            "dividend_yield_min": None,
            "interest_coverage_min": None,
            "market_cap_min": None,
            "net_profit_min": None,
            "eps_cagr_5yr_min": None,
            "asset_turnover_min": None,
            "sales_min": None
        }
    }

    result = apply_filters(latest_df, config)

    result = result[
        result["revenue_cagr_3y"] > 10
    ]

    declining = get_debt_declining_companies(df)

    result = result[
        result["company_id"].isin(declining)
    ]

    return result

if __name__ == "__main__":

    output_path = Path("output")
    output_path.mkdir(exist_ok=True)

    with pd.ExcelWriter(
    output_path / "screener_output.xlsx",
    engine="openpyxl"
    ) as writer:
        quality_compounder().to_excel(
        writer,
        sheet_name="Quality Compounder",
        index=False
        )

        value_pick().to_excel(
        writer,
        sheet_name="Value Pick",
        index=False
        )

        growth_accelerator().to_excel(
        writer,
        sheet_name="Growth Accelerator",
        index=False
        )

        dividend_champion().to_excel(
        writer,
        sheet_name="Dividend Champion",
        index=False
        )

        debt_free_blue_chip().to_excel(
        writer,
        sheet_name="Debt Free Blue Chip",
        index=False
        )

        turnaround_watch().to_excel(
        writer,
        sheet_name="Turnaround Watch",
        index=False
        )
        print("Screener workbook created successfully.")


