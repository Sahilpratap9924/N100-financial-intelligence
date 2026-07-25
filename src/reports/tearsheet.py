import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.reports.charts import (
    balance_sheet_chart,
    cashflow_chart,
    profit_chart,
    revenue_chart,
    roe_roce_chart,
)

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

OUTPUT_DIR = PROJECT_ROOT / "reports" / "tearsheets"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql("SELECT * FROM companies", conn)

profit = pd.read_sql("SELECT * FROM profitandloss", conn)

balance = pd.read_sql("SELECT * FROM balancesheet", conn)

cashflow = pd.read_sql("SELECT * FROM cashflow", conn)

ratios = pd.read_sql("SELECT * FROM completed_financial_ratios", conn)

conn.close()

pros_cons = pd.read_csv(PROJECT_ROOT / "output" / "pros_cons_generated.csv")

cashflow_intelligence = pd.read_excel(
    PROJECT_ROOT / "output" / "cashflow_intelligence.xlsx"
)

styles = getSampleStyleSheet()

title_style = styles["Heading1"]
title_style.alignment = TA_CENTER

heading_style = styles["Heading2"]

normal_style = styles["BodyText"]


def create_kpi_tiles(company, cf_info):

    data = [
        ["ROE", "ROCE", "Book Value"],
        [
            f"{company['roe_percentage']:.1f}%",
            f"{company['roce_percentage']:.1f}%",
            f"{company['book_value']:.1f}",
        ],
        ["Face Value", "CFO Quality", "CapEx"],
        [
            f"{company['face_value']:.1f}",
            str(cf_info["cfo_quality_label"]),
            str(cf_info["capital_allocation_label"]),
        ],
    ]

    table = Table(data, colWidths=[2.2 * inch] * 3)

    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
                ("BACKGROUND", (0, 2), (-1, 2), colors.lightblue),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    return table


def create_tearsheet(company_id):
    output_path = OUTPUT_DIR / f"{company_id}_tearsheet.pdf"
    if output_path.exists():
        print(f"Skipping existing {company_id}")
        return

    company_match = companies[companies["id"] == company_id]
    if company_match.empty:
        print(f"Skipping {company_id}: no company row found")
        return

    company = company_match.iloc[0]

    print(company_id)
    print("Profit:", len(profit[profit.company_id == company_id]))
    print("Balance:", len(balance[balance.company_id == company_id]))
    print("Cashflow:", len(cashflow[cashflow.company_id == company_id]))
    print("Ratios:", len(ratios[ratios.company_id == company_id]))
    print("Pros:", len(pros_cons[pros_cons.company_id == company_id]))
    print(
        "Cashflow Intelligence:",
        len(cashflow_intelligence[cashflow_intelligence.company_id == company_id]),
    )

    revenue = revenue_chart(profit, company_id)
    netprofit = profit_chart(profit, company_id)
    roe = roe_roce_chart(ratios, company_id)
    bs = balance_sheet_chart(balance, company_id)
    cf = cashflow_chart(cashflow, company_id)

    pdf = SimpleDocTemplate(str(output_path))
    story = []

    header = Table(
        [
            [
                Paragraph(
                    f"""
                <font color="white" size="20">
                <b>{company['company_name']}</b><br/>
                <font size="12">{company['id']}</font>
                </font>
                """,
                    title_style,
                )
            ]
        ],
        colWidths=[7 * inch],
    )

    header.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.navy),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ]
        )
    )

    story.append(header)
    story.append(Spacer(1, 0.2 * inch))

    cf_info_match = cashflow_intelligence[
        cashflow_intelligence["company_id"] == company_id
    ]
    if cf_info_match.empty:
        print(f"Skipping {company_id}: no cashflow intelligence data")
        return

    cf_info = cf_info_match.iloc[0]
    story.append(create_kpi_tiles(company, cf_info))
    story.append(Spacer(1, 0.3 * inch))

    chart_table = Table(
        [
            [
                Image(str(revenue), width=3.2 * inch, height=2.4 * inch),
                Image(str(netprofit), width=3.2 * inch, height=2.4 * inch),
            ]
        ],
        colWidths=[3.4 * inch, 3.4 * inch],
    )

    chart_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )

    story.append(chart_table)
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("<b>ROE vs ROCE Trend</b>", heading_style))
    story.append(Image(str(roe), width=6.5 * inch, height=2.8 * inch))
    story.append(PageBreak())
    story.append(Paragraph("<b>Balance Sheet Composition</b>", heading_style))
    story.append(Image(str(bs), width=6 * inch, height=3 * inch))
    story.append(Paragraph("<b>Cash Flow Analysis</b>", heading_style))
    story.append(Image(str(cf), width=6 * inch, height=3 * inch))

    pros = pros_cons[
        (pros_cons.company_id == company_id) & (pros_cons.type == "pro")
    ].head(6)

    cons = pros_cons[
        (pros_cons.company_id == company_id) & (pros_cons.type == "con")
    ].head(6)

    pros_story = [Paragraph("<b>Pros</b>", heading_style)]
    for _, row in pros.iterrows():
        pros_story.append(
            Paragraph(
                f'<font color="green">• {row["text"]}</font>',
                normal_style,
            )
        )

    cons_story = [Paragraph("<b>Cons</b>", heading_style)]
    for _, row in cons.iterrows():
        cons_story.append(
            Paragraph(
                f'<font color="red">• {row["text"]}</font>',
                normal_style,
            )
        )

    if cons.empty:
        cons_story.append(
            Paragraph(
                '<font color="green">No major concerns identified.</font>',
                normal_style,
            )
        )

    pc_table = Table(
        [[pros_story, cons_story]],
        colWidths=[3.4 * inch, 3.4 * inch],
    )

    pc_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.lightgrey),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(Spacer(1, 0.2 * inch))
    story.append(pc_table)

    latest_ratio = ratios[ratios.company_id == company_id].sort_values("year")
    if latest_ratio.empty:
        print(f"Skipping {company_id}: no ratio history available")
        return

    latest = latest_ratio.iloc[-1]
    story.append(Spacer(1, 0.2 * inch))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("<b>Capital Allocation Pattern</b>", heading_style))

    badge = Table(
        [[latest["capital_allocation_pattern"]]],
        colWidths=[3 * inch],
    )

    badge.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ]
        )
    )

    story.append(badge)
    pdf.build(story)

    import os

    for img in [revenue, netprofit, roe, bs, cf]:
        if os.path.exists(img):
            os.remove(img)

    print(f"Generated {company_id}")


if __name__ == "__main__":
    create_tearsheet("SBIN")
