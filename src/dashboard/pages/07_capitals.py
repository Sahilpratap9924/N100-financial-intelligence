import streamlit as st
import plotly.express as px

from src.dashboard.utils.db import (
    get_companies,
    get_cf,
    get_ratios
)

st.title("💰 Capital Allocation")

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

cf = get_cf(company_id)

ratios = get_ratios(company_id)
cf = cf.sort_values("year")
ratios = ratios.sort_values("year")

fig = px.bar(
    cf,
    x="year",
    y=[
        "operating_activity",
        "investing_activity",
        "financing_activity"
    ],
    barmode="group",
    title="Cash Flow Activities"
)

st.plotly_chart(fig, width="stretch")

fig2 = px.line(
    ratios,
    x="year",
    y="free_cash_flow",
    markers=True,
    title="Free Cash Flow"
)

st.plotly_chart(fig2, width="stretch")

latest = ratios.sort_values("year").iloc[-1]

st.subheader("Latest Capital Allocation")

st.metric(
    "Pattern",
    latest["capital_allocation_pattern"]
)

st.metric(
    "Cash Flow Quality",
    latest["cfo_quality_rating"]
)