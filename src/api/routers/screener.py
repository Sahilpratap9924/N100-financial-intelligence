import pandas as pd
from fastapi import APIRouter

from src.api.database import get_connection

router = APIRouter(tags=["Screener"])


@router.get("/screener")
def screener(
    min_roe: float | None = None,
    max_debt: float | None = None,
    sector: str | None = None,
):

    query = """
    SELECT
        c.id,
        c.company_name,
        s.broad_sector,
        r.roe,
        r.debt_to_equity,
        r.opm,
        r.composite_quality_score
    FROM companies c
    JOIN sectors s
    ON c.id=s.company_id
    JOIN completed_financial_ratios r
    ON c.id=r.company_id
    WHERE r.year=(
    SELECT MAX(year)
    FROM completed_financial_ratios
    WHERE company_id=c.id
    )
    """

    conditions = []
    params = []
    if min_roe is not None:
        conditions.append("r.roe >= ?")
        params.append(min_roe)

    if max_debt is not None:
        conditions.append("r.debt_to_equity <= ?")
        params.append(max_debt)

    if sector:
        conditions.append("s.broad_sector = ?")
        params.append(sector)

    if conditions:
        query += " AND " + " AND ".join(conditions)

    query += """
    ORDER BY
        r.composite_quality_score DESC
    """

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    df = df.replace([float("inf"), float("-inf")], None)

    return df.to_dict("records")
