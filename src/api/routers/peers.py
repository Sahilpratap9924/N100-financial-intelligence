import pandas as pd
from fastapi import APIRouter

from src.api.database import get_connection

router = APIRouter(tags=["Peers"])


@router.get("/peers/{ticker}")
def get_peers(ticker: str):
    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT peer_group_name
        FROM peer_groups
        WHERE company_id = ?
        """,
        (ticker.upper(),),
    )

    row = cur.fetchone()

    if row is None:
        sector_query = """
        SELECT broad_sector
        FROM sectors
        WHERE company_id = ?
        """
        sector_row = cur.execute(sector_query, (ticker.upper(),)).fetchone()
        conn.close()

        if sector_row is None:
            return []

        sector = sector_row["broad_sector"]
        fallback_query = """
        SELECT
            c.id,
            c.company_name,
            s.broad_sector,
            s.market_cap_category,
            r.roe,
            r.roce,
            r.opm,
            r.debt_to_equity,
            r.interest_coverage,
            r.asset_turnover,
            r.revenue_cagr_5y,
            r.pat_cagr_5y,
            r.composite_quality_score
        FROM companies c
        JOIN sectors s ON c.id = s.company_id
        JOIN completed_financial_ratios r ON c.id = r.company_id
        WHERE s.broad_sector = ?
          AND r.year = (
              SELECT MAX(year)
              FROM completed_financial_ratios
              WHERE company_id = c.id
          )
        ORDER BY r.composite_quality_score DESC
        """
        conn = get_connection()
        df = pd.read_sql(fallback_query, conn, params=[sector])
        conn.close()
        df = df.round(2)
        df = df.astype(object)
        df = df.where(pd.notna(df), None)
        df = df.replace([float("inf"), float("-inf")], None)
        return df.to_dict("records")

    peer_group = row["peer_group_name"]
    query = """
    SELECT

        c.id,
        c.company_name,

        p.peer_group_name,
        p.is_benchmark,

        s.broad_sector,
        s.market_cap_category,

        r.roe,
        r.roce,
        r.opm,
        r.debt_to_equity,
        r.interest_coverage,
        r.asset_turnover,
        r.revenue_cagr_5y,
        r.pat_cagr_5y,
        r.composite_quality_score

    FROM peer_groups p

    JOIN companies c
        ON p.company_id = c.id

    JOIN sectors s
        ON p.company_id = s.company_id

    JOIN completed_financial_ratios r
        ON p.company_id = r.company_id

    WHERE
        p.peer_group_name = ?

    AND
        r.year = (
            SELECT MAX(year)
            FROM completed_financial_ratios
            WHERE company_id = p.company_id
        )

    ORDER BY
        r.composite_quality_score DESC
    """
    df = pd.read_sql(query, conn, params=[peer_group])

    conn.close()
    df = df.round(2)
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    df = df.replace([float("inf"), float("-inf")], None)

    return df.to_dict("records")
