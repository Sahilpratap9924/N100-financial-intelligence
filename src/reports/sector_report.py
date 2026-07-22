from pathlib import Path
import sys
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "reports" / "sector_reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql(
    "SELECT * FROM companies",
    conn,
)

sectors = pd.read_sql(
    "SELECT * FROM sectors",
    conn,
)

ratios = pd.read_sql(
    "SELECT * FROM completed_financial_ratios",
    conn,
)

conn.close()

styles = getSampleStyleSheet()

title_style = styles["Heading1"]
title_style.alignment = TA_CENTER

heading_style = styles["Heading2"]

normal_style = styles["BodyText"]

latest_ratios = (
    ratios
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

sector_df = (
    sectors.merge(
        companies,
        left_on="company_id",
        right_on="id",
        how="left",
    )
    .merge(
        latest_ratios,
        on="company_id",
        how="left",
    )
)

def create_sector_report(sector_name):

    df = sector_df[
        sector_df["broad_sector"] == sector_name
    ].copy()

    if df.empty:
        print(f"No data for {sector_name}")
        return
    
    avg_roe = df["roe"].mean()
    avg_roce = df["roce"].mean()
    avg_cagr = df["revenue_cagr_3y"].mean()

    company_count = len(df)

    pdf = SimpleDocTemplate(
            str(
                OUTPUT_DIR /
                f"{sector_name}.pdf"
            )
        )

    story = []
    story.append(
        Paragraph(
            sector_name,
            title_style,
        )
    )

    story.append(
        Spacer(
            1,
            0.25 * inch,
        )
    )

    data = [

        ["Companies", company_count],

        ["Average ROE", f"{avg_roe:.2f}%"],

        ["Average ROCE", f"{avg_roce:.2f}%"],

        ["Average Revenue CAGR", f"{avg_cagr:.2f}%"],

    ]

    table = Table(
        data,
        colWidths=[3*inch,2*inch]
    )

    table.setStyle(
        TableStyle(
            [
                ("GRID",(0,0),(-1,-1),0.5,colors.grey),
                ("BACKGROUND",(0,0),(-1,-1),colors.whitesmoke),
                ("BOTTOMPADDING",(0,0),(-1,-1),8),
            ]
        )
    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.3*inch,
        )
    )

    story.append(
        Paragraph(
            "<b>Top Companies</b>",
            heading_style,
        )
    )

    top = (
        df[
            [
                "company_id",
                "company_name",
                "roe",
                "roce",
                "revenue_cagr_3y",
            ]
        ]
        .sort_values(
            "roe",
            ascending=False,
        )
    )

    rows = [
        [
            "Ticker",
            "Company",
            "ROE",
            "ROCE",
            "Revenue CAGR",
        ]
    ]

    for _, row in top.iterrows():

        rows.append(
            [
                row["company_id"],
                row["company_name"],
                f"{row['roe']:.2f}",
                f"{row['roce']:.2f}",
                f"{row['revenue_cagr_3y']:.2f}",
            ]
        )

    ranking = Table(rows)

    ranking.setStyle(
        TableStyle(
            [
                ("GRID",(0,0),(-1,-1),0.3,colors.grey),
                ("BACKGROUND",(0,0),(-1,0),colors.lightblue),
                ("FONTSIZE",(0,0),(-1,-1),8),
            ]
        )
    )

    story.append(ranking)

    pdf.build(story)

    print(f"Generated {sector_name}")

if __name__ == "__main__":

    for sector in sorted(
        sector_df["broad_sector"]
        .dropna()
        .unique()
    ):

        create_sector_report(sector)