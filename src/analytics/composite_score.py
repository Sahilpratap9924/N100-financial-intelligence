import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT/"db"/"nifty100.db"

conn = sqlite3.connect(DB_PATH)

df=pd.read_sql(
    "SELECT * FROM completed_financial_ratios",
    conn
)

def normalize(series):
    minimum = series.min()
    maximum = series.max()
    if(maximum == minimum):

        return pd.Series(
            50,
            index=series.index
        )
    
    return (
    (series - minimum) 
    /
    (maximum - minimum)
    *100
    )

df["roe_score"] = normalize(df["roe"])

df["roce_score"] = normalize(df["roce"])

df["npm_score"] = normalize(
    df["net_profit_margin"]
)

df["fcf_score"] = normalize(
    df["free_cash_flow"]
)

df["cfo_score"] = normalize(
    df["cfo_quality_score"]
)

df["revenue_growth_score"] = normalize(
    df["revenue_cagr_5y"]
)

df["pat_growth_score"] = normalize(
    df["pat_cagr_5y"]
)

df["de_score"] = 100-normalize(
    df["debt_to_equity"]
)

df["icr_score"] = normalize(
    df["interest_coverage"]
)

df["positive_fcf_score"] = np.where(

    df["free_cash_flow"]>0,

    100,

    0

)
score_columns = [
    "roe_score",
    "roce_score",
    "npm_score",
    "fcf_score",
    "cfo_score",
    "revenue_growth_score",
    "pat_growth_score",
    "de_score",
    "icr_score",
    "positive_fcf_score"
]

df[score_columns] = df[score_columns].fillna(0)

df["composite_quality_score"]=(

      df["roe_score"]*0.15

    + df["roce_score"]*0.10

    + df["npm_score"]*0.10

    + df["fcf_score"]*0.15

    + df["cfo_score"]*0.10

    + df["positive_fcf_score"]*0.05

    + df["revenue_growth_score"]*0.10

    + df["pat_growth_score"]*0.10

    + df["de_score"]*0.10

    + df["icr_score"]*0.05

)



print(df[
    [
        "roe_score",
        "roce_score",
        "npm_score",
        "fcf_score",
        "cfo_score",
        "revenue_growth_score",
        "pat_growth_score",
        "de_score",
        "icr_score"
    ]
].isnull().sum())

print(

    df[
        [
            "company_id",

            "year",

            "composite_quality_score"
        ]
    ].head()

)

df.to_sql(

    "completed_financial_ratios",

    conn,

    if_exists="replace",

    index=False

)

