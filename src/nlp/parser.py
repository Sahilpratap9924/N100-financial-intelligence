import re
from pathlib import Path

import pandas as pd

# -------------------------------------------------------
# Paths
# -------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" /"raw"/ "analysis.xlsx"

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# -------------------------------------------------------
# Regex
# -------------------------------------------------------

pattern = re.compile(
    r"(\d+)\s*Years?:?\s*([\d.]+)%",
    re.IGNORECASE,
)

FIELDS = [
    "compounded_sales_growth",
    "compounded_profit_growth",
    "stock_price_cagr",
    "roe",
]

# -------------------------------------------------------
# Read Excel
# -------------------------------------------------------

df = pd.read_excel(
    INPUT_FILE,
    sheet_name="Analysis",
    header=1,
)

parsed_rows = []
failed_rows = []

# -------------------------------------------------------
# Parse
# -------------------------------------------------------

for _, row in df.iterrows():

    company = row["company_id"]

    for field in FIELDS:

        value = row[field]

        if pd.isna(value):
            continue

        text = str(value).strip()

        match = pattern.search(text)

        if match:

            parsed_rows.append(
                {
                    "company_id": company,
                    "metric_type": field,
                    "period_years": int(match.group(1)),
                    "value_pct": float(match.group(2)),
                }
            )

        else:

            failed_rows.append(
                {
                    "company_id": company,
                    "metric_type": field,
                    "original_text": text,
                }
            )

# -------------------------------------------------------
# Save
# -------------------------------------------------------

parsed_df = pd.DataFrame(parsed_rows)
failed_df = pd.DataFrame(failed_rows)

parsed_df.to_csv(
    OUTPUT_DIR / "analysis_parsed.csv",
    index=False,
)

failed_df.to_csv(
    OUTPUT_DIR / "parse_failures.csv",
    index=False,
)

import sqlite3

# -------------------------------------------------------
# Cross Validation
# -------------------------------------------------------

conn = sqlite3.connect(PROJECT_ROOT / "db" / "nifty100.db")

ratios = pd.read_sql(
    """
    SELECT
        company_id,
        year,
        revenue_cagr_3y,
        revenue_cagr_5y,
        revenue_cagr_10y,
        pat_cagr_3y,
        pat_cagr_5y,
        pat_cagr_10y
    FROM completed_financial_ratios
    """,
    conn,
)

conn.close()

# Use latest available record for each company
ratios = (
    ratios.sort_values("year")
          .groupby("company_id")
          .tail(1)
)

validation_rows = []

for _, row in parsed_df.iterrows():

    company = row["company_id"]
    metric = row["metric_type"]
    period = row["period_years"]
    parsed_value = row["value_pct"]

    db_row = ratios[ratios["company_id"] == company]

    if db_row.empty:
        continue

    db_row = db_row.iloc[0]

    computed = None

    if metric == "compounded_sales_growth":
        if period == 3:
            computed = db_row["revenue_cagr_3y"]
        elif period == 5:
            computed = db_row["revenue_cagr_5y"]
        elif period == 10:
            computed = db_row["revenue_cagr_10y"]

    elif metric == "compounded_profit_growth":
        if period == 3:
            computed = db_row["pat_cagr_3y"]
        elif period == 5:
            computed = db_row["pat_cagr_5y"]
        elif period == 10:
            computed = db_row["pat_cagr_10y"]

    # Skip metrics that don't have matching Ratio Engine values
    if computed is None or pd.isna(computed):
        continue

    difference = abs(parsed_value - computed)

    if difference > 5:

        validation_rows.append(
            {
                "company_id": company,
                "metric_type": metric,
                "period_years": period,
                "parsed_value": parsed_value,
                "computed_value": computed,
                "difference_pct": round(difference, 2),
            }
        )

validation_df = pd.DataFrame(validation_rows)

validation_df.to_csv(
    OUTPUT_DIR / "cagr_validation.csv",
    index=False,
)

print(f"Divergence >5% : {len(validation_df)}")