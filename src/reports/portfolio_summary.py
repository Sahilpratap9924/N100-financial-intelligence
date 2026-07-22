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
latest_ratios = (
    ratios
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

conn.close()

portfolio = (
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

company_count = portfolio["company_id"].nunique()

sector_count = portfolio["broad_sector"].nunique()

avg_roe = portfolio["roe"].mean()

avg_roce = portfolio["roce"].mean()

avg_cagr = portfolio["revenue_cagr_3y"].mean()

avg_de = portfolio["debt_to_equity"].mean()

sector_distribution = (
    portfolio
    .groupby("broad_sector")
    .size()
    .reset_index(name="Companies")
    .sort_values("Companies", ascending=False)
)

top10 = (
    portfolio[
        [
            "company_id",
            "company_name",
            "roe",
            "roce",
            "revenue_cagr_3y",
            "capital_allocation_pattern",
        ]
    ]
    .sort_values("roe", ascending=False)
    .head(10)
)

sector_summary = (
    portfolio
    .groupby("broad_sector")
    .agg(
        avg_roe=("roe", "mean"),
        avg_roce=("roce", "mean"),
        avg_growth=("revenue_cagr_3y", "mean"),
        avg_debt=("debt_to_equity", "mean"),
    )
)

highest_roe_sector = sector_summary["avg_roe"].idxmax()

highest_growth_sector = sector_summary["avg_growth"].idxmax()

most_leveraged_sector = sector_summary["avg_debt"].idxmax()

lowest_debt_sector = sector_summary["avg_debt"].idxmin()

allocation = (
    portfolio["capital_allocation_pattern"]
    .value_counts()
    .reset_index()
)

allocation.columns = [
    "Pattern",
    "Companies",
]

styles = getSampleStyleSheet()

title_style = styles["Heading1"]
title_style.alignment = TA_CENTER

heading_style = styles["Heading2"]

normal_style = styles["BodyText"]


def create_portfolio_summary():
    pdf_path = PROJECT_ROOT / "reports" / "Portfolio_Summary.pdf"
    pdf = SimpleDocTemplate(str(pdf_path))

    story = []
    story.append(Paragraph("Portfolio Summary", title_style))
    story.append(Spacer(1, 0.2 * inch))

    summary_data = [
        ["Company Count", str(company_count)],
        ["Sector Count", str(sector_count)],
        ["Average ROE", f"{avg_roe:.2f}%"],
        ["Average ROCE", f"{avg_roce:.2f}%"],
        ["Average Revenue CAGR", f"{avg_cagr:.2f}%"],
        ["Average Debt/Equity", f"{avg_de:.2f}"],
        ["Highest ROE Sector", highest_roe_sector],
        ["Highest Growth Sector", highest_growth_sector],
        ["Most Leveraged Sector", most_leveraged_sector],
        ["Lowest Debt Sector", lowest_debt_sector],
    ]

    summary_table = Table(summary_data, colWidths=[3.2 * inch, 2.4 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(summary_table)
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("<b>Sector Distribution</b>", heading_style))

    sector_rows = [["Sector", "Companies"]]
    for _, row in sector_distribution.iterrows():
        sector_rows.append([row["broad_sector"], str(row["Companies"])])

    sector_table = Table(sector_rows, colWidths=[3.2 * inch, 1.8 * inch])
    sector_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(sector_table)
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("<b>Top 10 Companies by ROE</b>", heading_style))

    top_rows = [["Ticker", "Company", "ROE", "ROCE", "Revenue CAGR", "Capital Allocation"]]
    for _, row in top10.iterrows():
        top_rows.append(
            [
                row["company_id"],
                row["company_name"],
                f"{row['roe']:.2f}%",
                f"{row['roce']:.2f}%",
                f"{row['revenue_cagr_3y']:.2f}%",
                str(row["capital_allocation_pattern"]),
            ]
        )

    top_table = Table(top_rows)
    top_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]
        )
    )

    story.append(top_table)
    pdf.build(story)
    print(f"Generated {pdf_path.name}")


if __name__ == "__main__":
    create_portfolio_summary()