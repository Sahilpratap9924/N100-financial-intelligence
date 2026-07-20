import streamlit as st
import plotly.express as px

from src.dashboard.utils.db import (
    get_companies,
    get_company_profile,
    get_pl_chart,
    get_ratio_chart,
)
st.title("🏢 Company Profile")

st.markdown("---")
companies = get_companies()

if companies.empty:
    st.error("No companies found.")
    st.stop()

selected_company = st.selectbox(
    "Select Company",
    companies["company_name"].tolist()
)

company_id = companies.loc[
    companies["company_name"] == selected_company,
    "id"
].iloc[0]

profile = get_company_profile(company_id)
pl = get_pl_chart(company_id)
ratios = get_ratio_chart(company_id)

if profile.empty:
    st.warning("Company data not available.")
    st.stop()

info = profile.iloc[0]

st.subheader(info["company_name"])

st.write(f"**Sector:** {info['broad_sector']}")
st.write(f"**Sub Sector:** {info['sub_sector']}")
st.write(f"**Website:** {info['website']}")
st.write(f"**Face Value:** {info['face_value']}")
st.write(f"**Book Value:** {info['book_value']}")

st.markdown("### About Company")

st.write(info["about_company"])

c1, c2, c3, c4, c5, c6 = st.columns(6)

c1.metric("ROE", f"{info['roe_percentage']:.2f}%")
c2.metric("ROCE", f"{info['roce_percentage']:.2f}%")
c3.metric("Face Value", info["face_value"])
c4.metric("Book Value", info["book_value"])
c5.metric("Sector", info["broad_sector"])
c6.metric("Sub Sector", info["sub_sector"])

fig_sales = px.line(
    pl,
    x="year",
    y=["sales", "net_profit"],
    markers=True,
    title="Revenue vs Net Profit"
)

fig_ratio = px.line(
    ratios,
    x="year",
    y=["roe", "roce"],
    markers=True,
    title="ROE vs ROCE"
)

left, right = st.columns(2)

with left:
    st.plotly_chart(
        fig_sales,
        use_container_width=True
    )

with right:
    st.plotly_chart(
        fig_ratio,
        use_container_width=True
    )

st.markdown("### Useful Links")

if info["website"]:
    st.write(f"🌐 Website: {info['website']}")

if info["nse_profile"]:
    st.write(f"📈 NSE Profile: {info['nse_profile']}")

if info["bse_profile"]:
    st.write(f"📊 BSE Profile: {info['bse_profile']}")