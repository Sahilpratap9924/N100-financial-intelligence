import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

ratios = pd.read_sql(
    "SELECT * FROM completed_financial_ratios",
    conn
)

peer_groups = pd.read_excel(
    PROJECT_ROOT / "data" /"raw"/ "peer_groups.xlsx"
)

df = ratios.merge(
    peer_groups,
    on="company_id",
    how="left"
)

metrics = [

    "roe",

    "roce",

    "net_profit_margin",

    "debt_to_equity",

    "free_cash_flow",

    "pat_cagr_5y",

    "revenue_cagr_5y",

    "eps_cagr_5y",

    "interest_coverage",

    "asset_turnover"

]

results = []

peer_groups = df["peer_group_name"].dropna().unique()

years = df["year"].dropna().unique()

for peer in peer_groups:

    for year in years:

        peer_df = df[
            (df["peer_group_name"] == peer)
            &
            (df["year"] == year)
        ].copy()

        if peer_df.empty:
            continue

        for metric in metrics:

            temp = peer_df.copy()

            temp = temp[
                temp[metric].notna()
            ].copy()

            if len(temp) == 0:
                continue

            if metric == "debt_to_equity":

                temp["percentile_rank"] = (
                    1 - temp[metric].rank(
                        method="average",
                        pct=True
                    )
                )

            else:

                temp["percentile_rank"] = (
                    temp[metric].rank(
                        method="average",
                        pct=True
                    )
                )

            temp = temp[
                [
                    "company_id",

                    "year",

                    "peer_group_name",

                    metric,

                    "is_benchmark",

                    "percentile_rank"
                ]
            ]

            temp = temp.rename(
                columns={
                    metric: "value"
                }
            )

            temp["metric"] = metric

            temp = temp[
                [
                    "company_id",
                    "peer_group_name",
                    "metric",
                    "value",
                    "percentile_rank",
                    "year",
                    "is_benchmark"
                ]
            ]

            results.append(temp)

final = pd.concat(
    results,
    ignore_index=True
)

final = final[
    [

        "company_id",

        "peer_group_name",

        "metric",

        "value",

        "percentile_rank",

        "year"

    ]
]

final.to_sql(

    "peer_percentiles",

    conn,

    if_exists="replace",

    index=False

)

print(final.head())

print()

print(final.shape)

print()

print(
    final.groupby(
        ["peer_group_name", "year"]
    ).size().head(20)
)