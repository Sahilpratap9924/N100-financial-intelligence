import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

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

df["year_order"] = (
    df["year"]
    .astype(str)
    .str.extract(r'(\d{4})')
    .astype(float)
)

latest_df = (
    df.sort_values("year_order")
      .groupby("company_id")
      .tail(1)
      .reset_index(drop=True)
)

metrics = [
    "roe",
    "roce",
    "net_profit_margin",
    "debt_to_equity",
    "free_cash_flow",
    "pat_cagr_5y",
    "revenue_cagr_5y",
    "composite_quality_score"
]

output = PROJECT_ROOT / "reports" / "radar_charts"

output.mkdir(
    parents=True,
    exist_ok=True
)

for company in latest_df["company_id"].unique():

    company_df = latest_df[
        latest_df["company_id"] == company
    ]

    peer = company_df.iloc[0]["peer_group_name"]

    year = company_df.iloc[0]["year"]

    peer_df = latest_df[
        (latest_df["peer_group_name"] == peer)
        &
        (latest_df["year"] == year)
    ]

    if pd.isna(peer):

        peer_df = latest_df.copy()

    peer_average = peer_df[
        metrics
    ].mean()

    company_values = company_df[
        metrics
    ].iloc[0]

    labels = metrics

    angles = np.linspace(
        0,
        2 * np.pi,
        len(labels),
        endpoint=False
    )

    angles = np.concatenate(
        (angles, [angles[0]])
    )

    company_plot = np.concatenate(
        (
            company_values.values,
            [company_values.values[0]]
        )
    )

    peer_plot = np.concatenate(
        (
            peer_average.values,
            [peer_average.values[0]]
        )
    )

    fig = plt.figure(figsize=(8, 8))

    ax = plt.subplot(
        111,
        polar=True
    )

    ax.plot(
    angles,
    company_plot,
    linewidth=2,
    label=company
    )

    ax.fill(
        angles,
        company_plot,
        alpha=0.25
    )

    ax.plot(
        angles,
        peer_plot,
        linestyle="--",
        linewidth=2,
        label="Peer Average"
    )

    ax.set_xticks(
        angles[:-1]
    )

    ax.set_xticklabels(labels)

    plt.title(company)

    plt.legend(
        loc="upper right"
    )

    plt.savefig(
        output / f"{company}_radar.png"
    )

    plt.close()