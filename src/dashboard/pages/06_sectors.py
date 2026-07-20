import streamlit as st
import plotly.express as px

from src.dashboard.utils.db import (
    get_latest_financials
)
st.title("🏭 Sector Analysis")

st.markdown("---")

df = get_latest_financials()
sector = st.selectbox(
    "Sector",
    sorted(df["broad_sector"].dropna().unique())
)

sector_df = df[
    df["broad_sector"] == sector
]

st.dataframe(
    sector_df[
        [
            "company_name",
            "roe",
            "roce",
            "debt_to_equity",
            "pe_ratio",
            "market_cap_crore",
            "composite_quality_score"
        ]
    ],
    width="stretch"
)
fig = px.bar(
    sector_df,
    x="company_name",
    y="roe",
    color="company_name",
    title=f"{sector} ROE Comparison"
)

st.plotly_chart(fig, width="stretch")

fig2 = px.treemap(
    sector_df,
    path=["company_name"],
    values="market_cap_crore",
    title=f"{sector} Market Capitalization"
)

st.plotly_chart(fig2, width="stretch")
sector_df = sector_df.copy()
sector_df["market_cap_crore"] = sector_df["market_cap_crore"].fillna(1)

fig3 = px.scatter(
    sector_df,
    x="roe",
    y="roce",
    size="market_cap_crore",
    color="composite_quality_score",
    hover_name="company_name",
    title="ROE vs ROCE"
)

st.plotly_chart(fig3, width="stretch")