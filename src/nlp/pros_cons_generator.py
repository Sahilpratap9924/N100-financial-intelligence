import sqlite3
from pathlib import Path

import pandas as pd

# -------------------------------------------------
# Paths
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# -------------------------------------------------
# Database
# -------------------------------------------------

conn = sqlite3.connect(DB_PATH)

# -------------------------------------------------
# Load tables
# -------------------------------------------------

ratios = pd.read_sql(
    "SELECT * FROM completed_financial_ratios",
    conn,
)

market = pd.read_sql(
    "SELECT * FROM market_cap",
    conn,
)

companies = pd.read_sql(
    "SELECT id, company_name FROM companies",
    conn,
)

sectors = pd.read_sql(
    "SELECT * FROM sectors",
    conn,
)

pl = pd.read_sql(
    "SELECT * FROM profitandloss",
    conn,
)

bs = pd.read_sql(
    "SELECT * FROM balancesheet",
    conn,
)

cf = pd.read_sql(
    "SELECT * FROM cashflow",
    conn,
)

conn.close()

# -------------------------------------------------
# Latest Year Data
# -------------------------------------------------

latest_ratios = (
    ratios.sort_values("year")
          .groupby("company_id")
          .tail(1)
)

latest_market = (
    market.sort_values("year")
          .groupby("company_id")
          .tail(1)
)

latest_pl = (
    pl.sort_values("year")
      .groupby("company_id")
      .tail(1)
)

latest_bs = (
    bs.sort_values("year")
      .groupby("company_id")
      .tail(1)
)

latest_cf = (
    cf.sort_values("year")
      .groupby("company_id")
      .tail(1)
)

# Empty list to collect pros and cons
results = []

def add_result(company_id, rule_id, text, confidence, kind):
    if confidence >= 60:
        results.append({
            "company_id": company_id,
            "type": kind,
            "rule_id": rule_id,
            "text": text,
            "confidence_pct": confidence
        })

for company, grp in ratios.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 3:
        continue

    last3 = grp.tail(3)

    if (last3["roe"] > 20).all():

        confidence = min(100, int(last3["roe"].mean() * 3))

        add_result(
            company,
            "PRO_01",
            "Consistently high return on equity above 20% demonstrates exceptional capital efficiency.",
            confidence,
            "pro"
        )

for company, grp in ratios.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 5:
        continue

    last5 = grp.tail(5)

    if (last5["free_cash_flow"] > 0).all():

        add_result(
            company,
            "PRO_02",
            "Strong free cash flow generation over 5 years signals healthy business fundamentals.",
            90,
            "pro"
        )

for _, row in latest_ratios.iterrows():

    if pd.notna(row["debt_to_equity"]) and row["debt_to_equity"] == 0:

        add_result(
            row["company_id"],
            "PRO_03",
            "Debt-free balance sheet provides financial flexibility and eliminates interest burden.",
            95,
            "pro"
        )

for _, row in latest_ratios.iterrows():

    if pd.notna(row["revenue_cagr_5y"]) and row["revenue_cagr_5y"] > 15:

        confidence = min(
            100,
            int(row["revenue_cagr_5y"] * 4),
        )

        add_result(
            row["company_id"],
            "PRO_04",
            "Revenue growing at above 15% CAGR over 5 years reflects strong business momentum.",
            confidence,
            "pro"
        )

pros = pd.DataFrame(results)

pros.to_csv(
    OUTPUT_DIR / "pros_cons_generated.csv",
    index=False,
)

# -------------------------------------------------
# PRO_05
# OPM > 25%
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if pd.notna(row["opm"]) and row["opm"] > 25:

        confidence = min(100, int(row["opm"] * 3))

        add_result(
            row["company_id"],
            "PRO_05",
            "Operating profit margin above 25% indicates strong pricing power and cost discipline.",
            confidence,
            "pro",
        )

# -------------------------------------------------
# PRO_06
# PAT CAGR >20%
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if pd.notna(row["pat_cagr_5y"]) and row["pat_cagr_5y"] > 20:

        confidence = min(100, int(row["pat_cagr_5y"] * 4))

        add_result(
            row["company_id"],
            "PRO_06",
            "Net profit compounding at above 20% over 5 years creates significant shareholder value.",
            confidence,
            "pro",
        )

# -------------------------------------------------
# PRO_07
# High ICR
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["interest_coverage"])
        and row["interest_coverage"] > 10
    ) or (
        pd.notna(row["debt_to_equity"])
        and row["debt_to_equity"] == 0
    ):

        add_result(
            row["company_id"],
            "PRO_07",
            "Very high interest coverage ratio reflects negligible financial stress from debt servicing.",
            90,
            "pro",
        )

# -------------------------------------------------
# PRO_08
# Dividend + Positive FCF
# -------------------------------------------------

market_latest = latest_market.set_index("company_id")

for _, row in latest_ratios.iterrows():

    cid = row["company_id"]

    if cid not in market_latest.index:
        continue

    m = market_latest.loc[cid]

    if (
        pd.notna(m["dividend_yield_pct"])
        and m["dividend_yield_pct"] > 2
        and pd.notna(row["free_cash_flow"])
        and row["free_cash_flow"] > 0
    ):

        add_result(
            cid,
            "PRO_08",
            "Consistent dividend yield above 2% backed by positive free cash flow.",
            85,
            "pro",
        )

pros = pd.DataFrame(results)

pros.to_csv(
    OUTPUT_DIR / "pros_cons_generated.csv",
    index=False,
)

# -------------------------------------------------
# PRO_09
# EPS CAGR >15%
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["eps_cagr_5y"])
        and row["eps_cagr_5y"] > 15
    ):

        confidence = min(
            100,
            int(row["eps_cagr_5y"] * 4),
        )

        add_result(
            row["company_id"],
            "PRO_09",
            "Earnings per share growing above 15% CAGR indicates strong earnings quality and compounding.",
            confidence,
            "pro",
        )

# -------------------------------------------------
# PRO_10
# ROE improving 3 years
# -------------------------------------------------

for company, grp in ratios.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 3:
        continue

    last3 = grp.tail(3)

    roe = last3["roe"].tolist()

    if roe[0] < roe[1] < roe[2]:

        add_result(
            company,
            "PRO_10",
            "Return on equity improving for 3 consecutive years shows strengthening business quality.",
            85,
            "pro",
        )

# -------------------------------------------------
# PRO_11
# PAT CAGR > Revenue CAGR
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["revenue_cagr_5y"])
        and pd.notna(row["pat_cagr_5y"])
        and row["pat_cagr_5y"] > row["revenue_cagr_5y"]
    ):

        add_result(
            row["company_id"],
            "PRO_11",
            "Revenue growing slower than profits shows improving operating leverage and scale benefits.",
            80,
            "pro",
        )

# -------------------------------------------------
# PRO_12
# Assets up, Borrowings down
# -------------------------------------------------

for company, grp in bs.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        continue

    prev = grp.iloc[-2]
    curr = grp.iloc[-1]

    if (
        curr["total_assets"] > prev["total_assets"]
        and curr["borrowings"] < prev["borrowings"]
    ):

        add_result(
            company,
            "PRO_12",
            "Growing asset base funded by internal accruals reflects self-sustaining growth.",
            90,
            "pro",
        )

pros = pd.DataFrame(results)

pros = pros.drop_duplicates(
    subset=[
        "company_id",
        "rule_id",
    ]
)

pros.to_csv(
    OUTPUT_DIR / "pros_cons_generated.csv",
    index=False,
)

# -------------------------------------------------
# CON_01
# ROE < 10%
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if pd.notna(row["roe"]) and row["roe"] < 10:

        confidence = min(100, int((10 - row["roe"]) * 8 + 60))

        add_result(
            row["company_id"],
            "CON_01",
            "Low return on equity indicates weak profitability and inefficient capital utilization.",
            confidence,
            "con",
        )

# -------------------------------------------------
# CON_02
# Negative Free Cash Flow
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["free_cash_flow"])
        and row["free_cash_flow"] < 0
    ):

        add_result(
            row["company_id"],
            "CON_02",
            "Negative free cash flow may indicate pressure on internal cash generation.",
            85,
            "con",
        )

# -------------------------------------------------
# CON_03
# High Debt
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["debt_to_equity"])
        and row["debt_to_equity"] > 1
    ):

        confidence = min(100, int(row["debt_to_equity"] * 25))

        add_result(
            row["company_id"],
            "CON_03",
            "High debt-to-equity ratio increases financial risk.",
            confidence,
            "con",
        )

# -------------------------------------------------
# CON_04
# Weak Revenue Growth
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["revenue_cagr_5y"])
        and row["revenue_cagr_5y"] < 5
    ):

        add_result(
            row["company_id"],
            "CON_04",
            "Revenue growth below 5% suggests limited business expansion.",
            80,
            "con",
        )

pros_cons = pd.DataFrame(results)

pros_cons = pros_cons.drop_duplicates(
    subset=["company_id", "rule_id"]
)

pros_cons.to_csv(
    OUTPUT_DIR / "pros_cons_generated.csv",
    index=False,
)

# -------------------------------------------------
# CON_05
# Low Operating Margin
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["opm"])
        and row["opm"] < 10
    ):

        confidence = min(100, int((10 - row["opm"]) * 6 + 60))

        add_result(
            row["company_id"],
            "CON_05",
            "Low operating profit margin indicates weak pricing power or high operating costs.",
            confidence,
            "con",
        )

# -------------------------------------------------
# CON_06
# Weak Profit Growth
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["pat_cagr_5y"])
        and row["pat_cagr_5y"] < 5
    ):

        add_result(
            row["company_id"],
            "CON_06",
            "Profit growth below 5% over five years reflects weak earnings momentum.",
            80,
            "con",
        )

# -------------------------------------------------
# CON_07
# Weak Interest Coverage
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["interest_coverage"])
        and row["interest_coverage"] < 2
    ):

        confidence = min(
            100,
            int((2 - row["interest_coverage"]) * 20 + 60),
        )

        add_result(
            row["company_id"],
            "CON_07",
            "Low interest coverage indicates difficulty servicing debt from operating profits.",
            confidence,
            "con",
        )

# -------------------------------------------------
# CON_08
# Weak EPS Growth
# -------------------------------------------------

for _, row in latest_ratios.iterrows():

    if (
        pd.notna(row["eps_cagr_5y"])
        and row["eps_cagr_5y"] < 5
    ):

        add_result(
            row["company_id"],
            "CON_08",
            "Weak EPS growth suggests limited value creation for shareholders.",
            75,
            "con",
        )

# -------------------------------------------------
# CON_09
# Borrowings Increased
# -------------------------------------------------

for company, grp in bs.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        continue

    prev = grp.iloc[-2]
    curr = grp.iloc[-1]

    if (
        pd.notna(prev["borrowings"])
        and pd.notna(curr["borrowings"])
        and curr["borrowings"] > prev["borrowings"]
    ):

        add_result(
            company,
            "CON_09",
            "Borrowings have increased compared to the previous year, increasing financial leverage.",
            85,
            "con",
        )

# -------------------------------------------------
# CON_10
# Assets Declined
# -------------------------------------------------

for company, grp in bs.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        continue

    prev = grp.iloc[-2]
    curr = grp.iloc[-1]

    if (
        pd.notna(prev["total_assets"])
        and pd.notna(curr["total_assets"])
        and curr["total_assets"] < prev["total_assets"]
    ):

        add_result(
            company,
            "CON_10",
            "Total assets have declined from the previous year, indicating contraction.",
            80,
            "con",
        )

# -------------------------------------------------
# CON_11
# Borrowings Growing Faster Than Assets
# -------------------------------------------------

for company, grp in bs.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        continue

    prev = grp.iloc[-2]
    curr = grp.iloc[-1]

    asset_growth = curr["total_assets"] - prev["total_assets"]
    debt_growth = curr["borrowings"] - prev["borrowings"]

    if debt_growth > asset_growth:

        add_result(
            company,
            "CON_11",
            "Debt is increasing faster than the asset base, which may weaken the balance sheet.",
            90,
            "con",
        )

# -------------------------------------------------
# CON_12
# Declining ROE
# -------------------------------------------------

for company, grp in ratios.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 3:
        continue

    last3 = grp.tail(3)

    roe = last3["roe"].tolist()

    if roe[0] > roe[1] > roe[2]:

        add_result(
            company,
            "CON_12",
            "Return on equity has declined for three consecutive years, indicating deteriorating business quality.",
            85,
            "con",
        )

pros_cons = pd.DataFrame(results)

pros_cons = pros_cons.drop_duplicates(
    subset=["company_id", "rule_id"]
)

pros_cons = pros_cons.sort_values(
    ["company_id", "type", "rule_id"]
)

pros_cons.to_csv(
    OUTPUT_DIR / "pros_cons_generated.csv",
    index=False,
)


