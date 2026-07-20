import streamlit as st
import plotly.express as px
import pandas as pd

from src.dashboard.utils.db import(
    get_latest_financials
)

st.title("🏠 Nifty 100 Dashboard")

st.markdown("---")
df = get_latest_financials()
if df.empty:
    st.error("No financial data found.")
    st.stop()

years = sorted(df["year"].unique())

selected_year = st.sidebar.selectbox(
    "Financial Year",
    years,
    index=len(years)-1
)

df = df[df["year"] == selected_year]
average_roe = df["roe"].mean()
median_pe = df["pe_ratio"].median()
median_de = df["debt_to_equity"].median()
companies = df["company_id"].nunique()
median_growth = df["revenue_cagr_5y"].median()
debt_free = (df["debt_to_equity"] == 0).sum()

col1,col2,col3,col4,col5,col6 = st.columns(6)
col1.metric(
    "Average ROE",
    f"{average_roe:.2f}%"
)

col2.metric(
    "Median P/E",
    f"{median_pe:.2f}"
)

col3.metric(
    "Median D/E",
    f"{median_de:.2f}"
)

col4.metric(
    "Companies",
    companies
)

col5.metric(
    "Median Revenue CAGR",
    f"{median_growth:.2f}%"
)

col6.metric(
    "Debt Free",
    debt_free
)

sector = (
    df.groupby("broad_sector")
      .size()
      .reset_index(name="Companies")
)

fig = px.pie(
    sector,
    names="broad_sector",
    values="Companies",
    hole=0.45,
    title="Sector Distribution"
)

top = (
    df.sort_values(
        "composite_quality_score",
        ascending=False
    )
    .head(5)
)
st.dataframe(
    top[
        [
            "company_id",
            "company_name",
            "composite_quality_score",
            "roe",
            "roce"
        ]
    ],
    use_container_width=True
)

left,right = st.columns([3,2])
with left:

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("Top 5 Companies")

    st.dataframe(
        top[
            [
                "company_id",
                "company_name",
                "composite_quality_score",
                "roe",
                "roce"
            ]
        ],
        use_container_width=True
    )