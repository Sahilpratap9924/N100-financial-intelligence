import streamlit as st

from src.dashboard.utils.db import (
    get_companies,
    get_pl,
    get_bs,
    get_cf
)

st.title("📄 Annual Reports")

st.markdown("---")

companies = get_companies()

company = st.selectbox(
    "Company",
    companies["company_name"]
)

company_id = companies.loc[
    companies["company_name"] == company,
    "id"
].iloc[0]

pl = get_pl(company_id)
bs = get_bs(company_id)
cf = get_cf(company_id)

st.subheader("Profit & Loss")

st.dataframe(
    pl,
    width="stretch"
)

st.subheader("Balance Sheet")

st.dataframe(
    bs,
    width="stretch"
)

st.subheader("Cash Flow")

st.dataframe(
    cf,
    width="stretch"
)