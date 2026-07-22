import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)

cashflow = pd.read_sql(
    "SELECT * FROM cashflow",
    conn
)

cashflow_kpis = pd.read_sql(
    "SELECT * FROM cashflow_kpis",
    conn
)

profit = pd.read_sql(
    "SELECT * FROM profitandloss",
    conn
)

balancesheet = pd.read_sql(
    "SELECT * FROM balancesheet",
    conn
)

companies = pd.read_sql(
    "SELECT * FROM companies",
    conn
)

sectors = pd.read_sql(
    "SELECT * FROM sectors",
    conn
)

print("Database Loaded")

latest_cf = (
    cashflow
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

latest_kpi = (
    cashflow_kpis
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

latest_profit = (
    profit
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

latest_bs = (
    balancesheet
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)


def quality_label(score):

    if pd.isna(score):
        return None

    if score > 1:
        return "High Quality"

    if score >= 0.5:
        return "Moderate"

    return "Accrual Risk"


latest_kpi["cfo_quality_label"] = (
    latest_kpi["cfo_quality_score"]
    .apply(quality_label)
)

def capex_label(value):

    if pd.isna(value):
        return None

    if value < 3:
        return "Asset Light"

    if value <= 8:
        return "Moderate"

    return "Capital Intensive"


latest_kpi["capex_label"] = (
    latest_kpi["capex_intensity"]
    .apply(capex_label)
)

latest_cf["distress_flag"] = (

    (latest_cf["operating_activity"] < 0)

    &

    (latest_cf["financing_activity"] > 0)

)

# -------------------------------------------------
# Deleveraging Flag
# -------------------------------------------------

deleveraging = {}

for company, grp in balancesheet.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        deleveraging[company] = False
        continue

    prev = grp.iloc[-2]
    curr = grp.iloc[-1]

    cf = latest_cf.loc[
        latest_cf["company_id"] == company
    ]

    if cf.empty:
        deleveraging[company] = False
        continue

    deleveraging[company] = (
        cf.iloc[0]["financing_activity"] < 0
        and curr["borrowings"] < prev["borrowings"]
    )

latest_cf["deleveraging_flag"] = (
    latest_cf["company_id"].map(deleveraging)
)

# -------------------------------------------------
# FCF CAGR
# -------------------------------------------------

def calculate_cagr(first, last, years):

    if pd.isna(first) or pd.isna(last):
        return None

    if first <= 0 or last <= 0:
        return None

    return ((last / first) ** (1 / years) - 1) * 100


fcf_cagr = {}

for company, grp in cashflow_kpis.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 5:
        fcf_cagr[company] = None
        continue

    last5 = grp.tail(5)

    first = last5.iloc[0]["free_cash_flow"]
    last = last5.iloc[-1]["free_cash_flow"]

    fcf_cagr[company] = calculate_cagr(
        first,
        last,
        4
    )

latest_kpi["fcf_cagr_5yr"] = (
    latest_kpi["company_id"].map(fcf_cagr)
)

# -------------------------------------------------
# Merge
# -------------------------------------------------

final = (
    latest_kpi
    .merge(
        latest_cf[
            [
                "company_id",
                "distress_flag",
                "deleveraging_flag",
                "operating_activity",
                "financing_activity"
            ]
        ],
        on="company_id",
        how="left"
    )
    .merge(
        latest_profit[
            [
                "company_id",
                "net_profit"
            ]
        ],
        on="company_id",
        how="left"
    )
    .merge(
        sectors[
            [
                "company_id",
                "broad_sector",
                "sub_sector",
                "market_cap_category",
            ]
        ],
        on="company_id",
        how="left",
    )
)
final = final.rename(
    columns={
        "broad_sector": "sector",
        "capex_intensity": "capex_intensity_pct",
        "fcf_conversion": "fcf_conversion_pct",
        "capital_allocation_pattern": "capital_allocation_label",
    }
)

final = final[
    [
        "company_id",
        "sector",
        "sub_sector",
        "market_cap_category",
        "cfo_quality_score",
        "cfo_quality_label",
        "capex_intensity_pct",
        "capex_label",
        "fcf_cagr_5yr",
        "fcf_conversion_pct",
        "distress_flag",
        "deleveraging_flag",
        "capital_allocation_label",
    ]
]

# -----------------------------------------
# Fill missing values
# -----------------------------------------

final["distress_flag"] = final["distress_flag"].fillna(False)
final["deleveraging_flag"] = final["deleveraging_flag"].fillna(False)

final["sector"] = final["sector"].fillna("Unknown")
final["sub_sector"] = final["sub_sector"].fillna("Unknown")

final["market_cap_category"] = (
    final["market_cap_category"]
    .fillna("Unknown")
)


alerts = (
    latest_cf
    .merge(
        latest_profit[
            [
                "company_id",
                "net_profit"
            ]
        ],
        on="company_id",
        how="left"
    )
)

alerts = alerts[
    alerts["distress_flag"]
]

alerts = alerts[
    [
        "company_id",
        "operating_activity",
        "financing_activity",
        "net_profit"
    ]
]




duplicates = final["company_id"].duplicated().sum()



assert duplicates == 0

final.to_excel(
    OUTPUT_DIR / "cashflow_intelligence.xlsx",
    index=False
)

alerts.to_csv(
    OUTPUT_DIR / "distress_alerts.csv",
    index=False
)

