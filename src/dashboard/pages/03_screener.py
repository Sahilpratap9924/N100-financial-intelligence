import streamlit as st
import pandas as pd

from src.dashboard.utils.db import (
    get_latest_financials
)

st.title("🔍 Company Screener")

st.markdown("---")

df = get_latest_financials()

if df.empty:
    st.error("No data found.")
    st.stop()

sector = st.sidebar.multiselect(
    "Sector",
    sorted(df["broad_sector"].dropna().unique())
)

min_roe = st.sidebar.slider(
    "Minimum ROE",
    0.0,
    float(df["roe"].max()),
    15.0
)
min_roce = st.sidebar.slider(
    "Minimum ROCE",
    0.0,
    float(df["roce"].max()),
    15.0
)
max_de = st.sidebar.slider(
    "Maximum Debt/Equity",
    0.0,
    float(df["debt_to_equity"].max()),
    1.0
)
max_pe = st.sidebar.slider(
    "Maximum PE",
    0.0,
    float(df["pe_ratio"].max()),
    40.0
)
filtered = df.copy()
if sector:
    filtered = filtered[
        filtered["broad_sector"].isin(sector)
    ]

filtered = filtered[
    filtered["roe"] >= min_roe
]
filtered = filtered[
    filtered["roce"] >= min_roce
]
filtered = filtered[
    filtered["debt_to_equity"] <= max_de
]
filtered = filtered[
    filtered["pe_ratio"] <= max_pe
]
st.subheader(f"{len(filtered)} Companies Found")
st.dataframe(
    filtered[
        [
            "company_name",
            "broad_sector",
            "roe",
            "roce",
            "debt_to_equity",
            "pe_ratio",
            "market_cap_crore",
            "composite_quality_score"
        ]
    ],
    use_container_width=True
)
csv = filtered.to_csv(index=False)

st.download_button(
    "⬇ Download CSV",
    csv,
    file_name="screened_companies.csv"
)