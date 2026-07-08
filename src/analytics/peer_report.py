import sqlite3
import pandas as pd
from pathlib import Path
from openpyxl.styles import PatternFill

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)


def get_fill_for_percentile(value):
    if pd.isna(value):
        return None

    try:
        numeric_value = float(value)
    except (TypeError, ValueError):
        return None

    if numeric_value >= 0.75:
        return PatternFill(fill_type="solid", fgColor="90EE90")

    if numeric_value >= 0.25:
        return PatternFill(fill_type="solid", fgColor="FFFF99")

    return PatternFill(fill_type="solid", fgColor="FF9999")

peer_percentiles = pd.read_sql(
    "SELECT * FROM peer_percentiles",
    conn
)

ratios = pd.read_sql(
    "SELECT * FROM completed_financial_ratios",
    conn
)

peer_groups = pd.read_excel(
    PROJECT_ROOT/"data"/"raw"/"peer_groups.xlsx"
)

ratios["year_order"] = (
    ratios["year"]
    .astype(str)
    .str.extract(r'(\d{4})')
    .astype(float)
)

latest = (
    ratios
    .sort_values("year_order")
    .groupby("company_id")
    .tail(1)
)

latest = latest.merge(

    peer_groups,

    on="company_id",

    how="left"

)

peer_latest = peer_percentiles.merge(

    latest[
        [
            "company_id",
            "year"
        ]
    ],

    on=[
        "company_id",
        "year"
    ]

)

pivot = peer_latest.pivot_table(

    index="company_id",

    columns="metric",

    values="percentile_rank"

).reset_index()

pivot = pivot.rename(columns={
    "roe": "roe_percentile",
    "roce": "roce_percentile",
    "net_profit_margin": "npm_percentile",
    "debt_to_equity": "de_percentile",
    "free_cash_flow": "fcf_percentile",
    "pat_cagr_5y": "pat_cagr_percentile",
    "revenue_cagr_5y": "revenue_cagr_percentile",
    "eps_cagr_5y": "eps_cagr_percentile",
    "interest_coverage": "icr_percentile",
    "asset_turnover": "asset_turnover_percentile"
})

report = latest.merge(

    pivot,

    on="company_id",

    how="left"

)



output = PROJECT_ROOT/"output"

output.mkdir(
    exist_ok=True
)

writer = pd.ExcelWriter(

    output/"peer_comparison.xlsx",

    engine="openpyxl"

)

for peer in report["peer_group_name"].dropna().unique():
    sheet = report[
        report["peer_group_name"]==peer
    ].copy()

    sheet = sheet.sort_values(

        "composite_quality_score",

        ascending=False

    )

    sheet.to_excel(

        writer,

        sheet_name=peer[:31],

        index=False

    )

    worksheet = writer.sheets[peer[:31]]


    
    percentile_columns = [
        "roe_percentile",
        "roce_percentile",
        "npm_percentile",
        "de_percentile",
        "fcf_percentile",
        "pat_cagr_percentile",
        "revenue_cagr_percentile",
        "eps_cagr_percentile",
        "icr_percentile",
        "asset_turnover_percentile"
    ]

    gold_fill = PatternFill(

        fill_type="solid",
        fgColor="FFD700"

    )

    for col_name in percentile_columns:

        if col_name not in sheet.columns:
            continue

        excel_col = sheet.columns.get_loc(col_name) + 1

        for idx, value in enumerate(sheet[col_name], start=2):

            cell = worksheet.cell(
                row=idx,
                column=excel_col
            )

            fill = get_fill_for_percentile(value)

            if fill is not None:
                cell.fill = fill

            

    for idx, (_, row) in enumerate(sheet.iterrows(), start=2):

        if row["is_benchmark"]:

            for col in range(1, len(sheet.columns) + 1):

                worksheet.cell(
                    row=idx,
                    column=col
                ).fill = gold_fill

    numeric = sheet.select_dtypes(include="number")

    if numeric.dropna(how="all").empty:
        median_row = pd.Series(dtype=float)
    else:
        median_row = numeric.median()

    median_values = []

    for col in sheet.columns:

        if col == "company_id":
            median_values.append("Median")

        elif pd.api.types.is_numeric_dtype(sheet[col]):
            if sheet[col].dropna().empty:
                median_values.append("")
            else:
                median_values.append(sheet[col].median())

        else:
            median_values.append("")
        

    worksheet.append(median_values)


writer.close()

