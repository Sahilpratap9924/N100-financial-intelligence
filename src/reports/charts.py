from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

plt.style.use("ggplot")

TEMP_DIR = Path("temp_charts")
TEMP_DIR.mkdir(exist_ok=True)

def revenue_chart(df, company_id):
    """
    Creates 10-year Revenue Bar Chart
    """

    data = (
        df[df["company_id"] == company_id]
        .sort_values("year")
    )

    plt.figure(figsize=(6,3))

    plt.bar(
        data["year"].astype(str),
        data["sales"]
    )

    plt.title("Revenue")

    plt.xticks(rotation=45)

    plt.tight_layout()

    path = TEMP_DIR / f"{company_id}_revenue.png"

    plt.savefig(path, dpi=200)

    plt.close()

    return path

def profit_chart(df, company_id):

    data = (
        df[df["company_id"] == company_id]
        .sort_values("year")
    )

    plt.figure(figsize=(6,3))

    plt.bar(
        data["year"].astype(str),
        data["net_profit"]
    )

    plt.title("Net Profit")

    plt.xticks(rotation=45)

    plt.tight_layout()

    path = TEMP_DIR / f"{company_id}_profit.png"

    plt.savefig(path, dpi=200)

    plt.close()

    return path

def roe_roce_chart(ratios, company_id):

    data = (
        ratios[ratios["company_id"] == company_id]
        .sort_values("year")
    )

    fig, ax = plt.subplots(figsize=(7,3))

    ax.plot(
        data["year"],
        data["roe"],
        marker="o",
        label="ROE"
    )

    ax.plot(
        data["year"],
        data["roce"],
        marker="s",
        label="ROCE"
    )

    ax.set_title("ROE vs ROCE")

    ax.legend()

    plt.tight_layout()

    path = TEMP_DIR / f"{company_id}_roe.png"

    plt.savefig(path, dpi=200)

    plt.close()

    return path

def balance_sheet_chart(bs, company_id):

    data = (
        bs[bs["company_id"] == company_id]
        .sort_values("year")
    )

    equity = (
        data["equity_capital"]
        + data["reserves"]
    )

    borrowings = data["borrowings"]

    other = data["other_liabilities"]

    plt.figure(figsize=(7,3))

    plt.bar(
        data["year"].astype(str),
        equity,
        label="Equity"
    )

    plt.bar(
        data["year"].astype(str),
        borrowings,
        bottom=equity,
        label="Borrowings"
    )

    plt.bar(
        data["year"].astype(str),
        other,
        bottom=equity + borrowings,
        label="Other Liabilities"
    )

    plt.legend()

    plt.title("Balance Sheet Composition")

    plt.tight_layout()

    path = TEMP_DIR / f"{company_id}_bs.png"

    plt.savefig(path, dpi=200)

    plt.close()

    return path

def cashflow_chart(cf, company_id):

    data = (
        cf[cf["company_id"] == company_id]
        .sort_values("year")
        .iloc[-1]
    )

    labels = [
        "CFO",
        "CFI",
        "CFF",
        "Net CF"
    ]

    values = [
        data["operating_activity"],
        data["investing_activity"],
        data["financing_activity"],
        data["net_cash_flow"]
    ]

    plt.figure(figsize=(6,3))

    plt.bar(labels, values)

    plt.title("Latest Cash Flow")

    plt.tight_layout()

    path = TEMP_DIR / f"{company_id}_cashflow.png"

    plt.savefig(path, dpi=200)

    plt.close()

    return path

if __name__ == "__main__":
    print("Chart module ready.")