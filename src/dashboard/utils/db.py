import sqlite3
import pandas as pd
import streamlit as st
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT/"db"/"nifty100.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

@st.cache_data(ttl=600)
def get_companies():
    conn = get_connection()
    df=pd.read_sql(
        "SELECT * FROM companies",
        conn
    )
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_ratios(company_id, year=None):

    conn = get_connection()

    if year is None:

        query = """
        SELECT *
        FROM completed_financial_ratios
        WHERE company_id=?
        """

        df = pd.read_sql(
            query,
            conn,
            params=[company_id]
        )

    else:

        query = """
        SELECT *
        FROM completed_financial_ratios
        WHERE company_id=?
        AND year=?
        """

        df = pd.read_sql(
            query,
            conn,
            params=[
                company_id,
                year
            ]
        )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_pl(company_id):

    conn=get_connection()

    df=pd.read_sql(
        """
        SELECT *
        FROM profitandloss
        WHERE company_id=?
        """,
        conn,
        params=[company_id]
    )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_bs(company_id):

    conn=get_connection()

    df=pd.read_sql(
        """
        SELECT *
        FROM balancesheet
        WHERE company_id=?
        """,
        conn,
        params=[company_id]
    )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_cf(company_id):

    conn=get_connection()

    df=pd.read_sql(
        """
        SELECT *
        FROM cashflow
        WHERE company_id=?
        """,
        conn,
        params=[company_id]
    )

    conn.close()

    return df


@st.cache_data(ttl=600)
def get_sectors():
    conn = get_connection()

    df = pd.read_sql(
        "SELECT * FROM sectors",
        conn
    )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_peers(company_id):

    conn = get_connection()

    # Find this company's peer group
    group = pd.read_sql(
        """
        SELECT peer_group_name
        FROM peer_groups
        WHERE company_id = ?
        """,
        conn,
        params=[company_id]
    )

    if group.empty:
        conn.close()
        return pd.DataFrame()

    peer_group = group.iloc[0]["peer_group_name"]

    # Get all companies in that peer group
    peers = pd.read_sql(
        """
        SELECT *
        FROM peer_groups
        WHERE peer_group_name = ?
        """,
        conn,
        params=[peer_group]
    )

    conn.close()

    return peers

@st.cache_data(ttl=600)
def get_valuation(company):

    return pd.DataFrame()



@st.cache_data(ttl=600)
def get_latest_financials():

    conn = get_connection()

    query = """
    SELECT
        r.*,
        c.company_name,
        s.broad_sector,
        s.sub_sector,
        m.market_cap_crore,
        m.pe_ratio,
        m.pb_ratio,
        m.ev_ebitda,
        m.dividend_yield_pct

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

    return df

@st.cache_data(ttl=600)
def get_company_profile(company_id):

    conn = get_connection()

    query = """
    SELECT
        c.*,
        s.broad_sector,
        s.sub_sector

    FROM companies c

    LEFT JOIN sectors s
    ON c.id=s.company_id

    WHERE c.id=?
    """

    df = pd.read_sql(
        query,
        conn,
        params=[company_id]
    )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_pl_chart(company_id):

    conn=get_connection()

    query="""
    SELECT
        year,
        sales,
        net_profit,
        eps
    FROM profitandloss
    WHERE company_id=?
    ORDER BY year
    """

    df=pd.read_sql(
        query,
        conn,
        params=[company_id]
    )

    conn.close()

    return df

@st.cache_data(ttl=600)
def get_ratio_chart(company_id):

    conn=get_connection()

    query="""
    SELECT
        year,
        roe,
        roce
    FROM completed_financial_ratios
    WHERE company_id=?
    ORDER BY year
    """

    df=pd.read_sql(
        query,
        conn,
        params=[company_id]
    )

    conn.close()

    return df



