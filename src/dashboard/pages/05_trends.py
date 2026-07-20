import streamlit as st
import plotly.express as px

from src.dashboard.utils.db import (
    get_companies,
    get_pl_chart,
    get_ratio_chart,
    get_ratios
)

st.title("📈 Financial Trends")

st.markdown("---")

companies = get_companies()

company = st.selectbox(
    "Select Company",
    companies["company_name"]
)

company_id = companies.loc[
    companies["company_name"] == company,
    "id"
].iloc[0]

pl = get_pl_chart(company_id)

ratios = get_ratio_chart(company_id)

all_ratios = get_ratios(company_id)

fig1 = px.line(
    pl,
    x="year",
    y="sales",
    markers=True,
    title="Revenue Trend"
)

st.plotly_chart(fig1, width="stretch")

fig2 = px.line(
    pl,
    x="year",
    y="net_profit",
    markers=True,
    title="Net Profit Trend"
)

st.plotly_chart(fig2, width="stretch")

fig3 = px.line(
    ratios,
    x="year",
    y=["roe", "roce"],
    markers=True,
    title="ROE vs ROCE"
)

st.plotly_chart(fig3, width="stretch")

fig4 = px.bar(
    all_ratios,
    x="year",
    y="free_cash_flow",
    title="Free Cash Flow"
)

st.plotly_chart(fig4, width="stretch")

fig5 = px.line(
    all_ratios,
    x="year",
    y="revenue_cagr_5y",
    markers=True,
    title="5-Year Revenue CAGR"
)

st.plotly_chart(fig5, width="stretch")