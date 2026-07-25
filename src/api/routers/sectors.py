import pandas as pd
from fastapi import APIRouter

from src.api.database import get_connection

router = APIRouter(tags=["Sectors"])


@router.get("/sectors")
def get_sectors():

    query = """
    SELECT
        s.broad_sector,
        COUNT(*) AS total_companies,

        AVG(r.roe) AS avg_roe,
        AVG(r.roce) AS avg_roce,
        AVG(r.opm) AS avg_opm,

        AVG(r.debt_to_equity) AS avg_debt_to_equity,
        AVG(r.interest_coverage) AS avg_interest_coverage,
        AVG(r.asset_turnover) AS avg_asset_turnover,

        AVG(r.revenue_cagr_5y) AS avg_revenue_growth,
        AVG(r.pat_cagr_5y) AS avg_profit_growth,

        AVG(r.composite_quality_score) AS avg_quality_score

    FROM sectors s

    JOIN completed_financial_ratios r
        ON s.company_id = r.company_id

    WHERE r.year = (
        SELECT MAX(year)
        FROM completed_financial_ratios
        WHERE company_id = s.company_id
    )

    GROUP BY s.broad_sector

    ORDER BY avg_quality_score DESC
    """
    conn = get_connection()

    df = pd.read_sql(query, conn)

    conn.close()

    df = df.round(2)
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    df = df.replace([float("inf"), float("-inf")], None)

    return df.to_dict("records")
