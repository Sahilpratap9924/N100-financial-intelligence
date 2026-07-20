import streamlit as st
import plotly.express as px

from src.dashboard.utils.db import (
    get_latest_financials,
    get_peers
)
st.title("📊 Peer Comparison")

st.markdown("---")

df = get_latest_financials()

company = st.selectbox(
    "Company",
    sorted(df["company_name"].unique())
)

company_id = df.loc[
    df["company_name"] == company,
    "company_id"
].iloc[0]

group = get_peers(company_id)

if group.empty:

    st.info(
        "No predefined peer group found. Showing companies from the same sector instead."
    )

    sector = df.loc[
        df["company_id"] == company_id,
        "broad_sector"
    ].iloc[0]

    peer_df = df[df["broad_sector"] == sector].copy()

    peer_df["is_benchmark"] = (
        peer_df["company_id"] == company_id
    ).astype(int)

else:

    peer_df = (
        df[df["company_id"].isin(group["company_id"])]
        .merge(
            group[["company_id", "is_benchmark"]],
            on="company_id",
            how="left"
        )
        .sort_values("is_benchmark", ascending=False)
    )


st.dataframe(
    peer_df[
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
    use_container_width=True
)

fig = px.bar(
    peer_df,
    x="company_name",
    y="composite_quality_score",
    color="company_name",
    title="Peer Quality Comparison"
)

st.plotly_chart(
    fig,
    use_container_width=True
)