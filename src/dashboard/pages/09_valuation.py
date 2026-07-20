import streamlit as st
import plotly.express as px
import pandas as pd

from src.dashboard.utils.db import (
    get_companies,
    get_latest_financials
)

st.title("💹 Valuation Dashboard")

st.markdown("---")

companies = get_companies()

df = get_latest_financials()

latest_year = df["year"].max()

df = df[df["year"] == latest_year]

company = st.selectbox(
    "Select Company",
    sorted(df["company_name"].unique())
)

company_df = df[df["company_name"] == company]

row = company_df.iloc[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "PE Ratio",
    f"{row['pe_ratio']:.2f}" if pd.notna(row["pe_ratio"]) else "N/A"
)

col2.metric(
    "PB Ratio",
    f"{row['pb_ratio']:.2f}" if pd.notna(row["pb_ratio"]) else "N/A"
)

col3.metric(
    "EV / EBITDA",
    f"{row['ev_ebitda']:.2f}" if pd.notna(row["ev_ebitda"]) else "N/A"
)

col4.metric(
    "Dividend Yield",
    f"{row['dividend_yield_pct']:.2f}%"
    if pd.notna(row["dividend_yield_pct"])
    else "N/A"
)

st.metric(
    "Market Capitalization (₹ Cr)",
    f"{row['market_cap_crore']:,.2f}"
    if pd.notna(row["market_cap_crore"])
    else "N/A"
)

sector = row["broad_sector"]

sector_df = df[df["broad_sector"] == sector]

avg_pe = sector_df["pe_ratio"].mean()
avg_pb = sector_df["pb_ratio"].mean()
avg_ev = sector_df["ev_ebitda"].mean()

comparison = pd.DataFrame({
    "Metric": [
        "PE Ratio",
        "PB Ratio",
        "EV/EBITDA"
    ],
    "Company": [
        row["pe_ratio"],
        row["pb_ratio"],
        row["ev_ebitda"]
    ],
    "Sector Average": [
        avg_pe,
        avg_pb,
        avg_ev
    ]
})

fig = px.bar(
    comparison,
    x="Metric",
    y=["Company", "Sector Average"],
    barmode="group",
    title="Company vs Sector Average"
)

st.plotly_chart(fig, width="stretch")

st.subheader("Sector Valuation Comparison")

st.dataframe(
    sector_df[
        [
            "company_name",
            "pe_ratio",
            "pb_ratio",
            "ev_ebitda",
            "market_cap_crore",
            "dividend_yield_pct"
        ]
    ],
    width="stretch"
)