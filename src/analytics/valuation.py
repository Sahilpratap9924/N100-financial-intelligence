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
# Database Connection
# -------------------------------------------------


def get_connection():
    return sqlite3.connect(DB_PATH)


# -------------------------------------------------
# Main
# -------------------------------------------------


def main():

    conn = get_connection()

    query = """
    SELECT
        r.company_id,
        c.company_name,
        s.broad_sector,
        r.year,

        r.free_cash_flow,

        m.market_cap_crore,
        m.pe_ratio,
        m.pb_ratio,
        m.ev_ebitda

    FROM completed_financial_ratios r

    LEFT JOIN companies c
        ON r.company_id = c.id

    LEFT JOIN sectors s
        ON r.company_id = s.company_id

    LEFT JOIN market_cap m
        ON r.company_id = m.company_id
        AND r.year = m.year
    """

    df = pd.read_sql(query, conn)

    conn.close()

    # ---------------------------------------------
    # Latest Year Only
    # ---------------------------------------------

    latest_year = df["year"].max()

    df = df[df["year"] == latest_year].copy()

    # ---------------------------------------------
    # FCF Yield
    # ---------------------------------------------

    df["FCF_yield_pct"] = (
        df["free_cash_flow"] /
        df["market_cap_crore"]
    ) * 100

    # ---------------------------------------------
    # Sector Median PE
    # ---------------------------------------------

    sector_median = (
        df.groupby("broad_sector")["pe_ratio"]
        .median()
        .rename("sector_median_pe")
    )

    df = df.merge(
        sector_median,
        on="broad_sector",
        how="left"
    )

    # ---------------------------------------------
    # PE Difference %
    # ---------------------------------------------

    df["PE_vs_sector_median_pct"] = (
        (
            df["pe_ratio"] -
            df["sector_median_pe"]
        )
        /
        df["sector_median_pe"]
    ) * 100

    # ---------------------------------------------
    # Flag
    # ---------------------------------------------

    def classify(row):

        if pd.isna(row["pe_ratio"]):
            return "N/A"

        if pd.isna(row["sector_median_pe"]):
            return "N/A"

        if row["pe_ratio"] > row["sector_median_pe"] * 1.5:
            return "Caution"

        if row["pe_ratio"] < row["sector_median_pe"] * 0.7:
            return "Discount"

        return "Fair"

    df["flag"] = df.apply(classify, axis=1)

    # ---------------------------------------------
    # Output Columns
    # ---------------------------------------------

    summary = df[
        [
            "company_id",
            "company_name",
            "broad_sector",
            "pe_ratio",
            "pb_ratio",
            "ev_ebitda",
            "FCF_yield_pct",
            "sector_median_pe",
            "PE_vs_sector_median_pct",
            "flag",
        ]
    ].rename(
        columns={
            "broad_sector": "sector",
            "sector_median_pe": "5yr_median_PE",
        }
    )

    # ---------------------------------------------
    # Save Excel
    # ---------------------------------------------

    summary.to_excel(
        OUTPUT_DIR / "valuation_summary.xlsx",
        index=False
    )

    # ---------------------------------------------
    # Save Flags CSV
    # ---------------------------------------------

    flags = summary[
        summary["flag"].isin(
            [
                "Caution",
                "Discount",
            ]
        )
    ]

    flags.to_csv(
        OUTPUT_DIR / "valuation_flags.csv",
        index=False
    )

    print("valuation_summary.xlsx created")
    print("valuation_flags.csv created")
    print(f"Rows : {len(summary)}")
    print(f"Flags: {len(flags)}")


if __name__ == "__main__":
    main()