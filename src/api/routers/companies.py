import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.database import get_connection

router = APIRouter(tags=["Companies"])


def sanitize_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    return df.replace([float("inf"), float("-inf")], None)


def get_company_id(ticker: str):

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT id
        FROM companies
        WHERE id = ?
        """,
        (ticker.upper(),),
    )

    row = cur.fetchone()

    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Company not found")

    return row["id"]


@router.get("/companies")
def get_companies(
    sector: str | None = None,
    market_cap_category: str | None = None,
    search: str | None = None,
):
    query = """
    SELECT
        c.id,
        c.company_name,
        s.broad_sector,
        s.sub_sector,
        s.market_cap_category,
        r.roe,
        r.roce
    FROM companies c
    JOIN sectors s
    ON c.id = s.company_id
    JOIN completed_financial_ratios r
    ON c.id = r.company_id
    WHERE r.year = (
        SELECT MAX(year)
        FROM completed_financial_ratios
        WHERE company_id = c.id
    )
    """

    conditions = []

    params = []

    if sector:

        conditions.append("s.broad_sector = ?")

        params.append(sector)

    if market_cap_category:

        conditions.append("s.market_cap_category = ?")

        params.append(market_cap_category)

    if search:

        conditions.append("(c.id LIKE ? OR c.company_name LIKE ?)")

        params.extend([f"%{search}%", f"%{search}%"])

    if conditions:

        query += " AND " + " AND ".join(conditions)

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return sanitize_df(df).to_dict("records")


@router.get("/companies/{ticker}")
def company_profile(ticker: str):

    query = """
    SELECT *
    FROM companies c
    LEFT JOIN sectors s
        ON c.id = s.company_id
    LEFT JOIN completed_financial_ratios r
        ON c.id = r.company_id
    WHERE c.id = ?
    ORDER BY r.year DESC
    LIMIT 1
    """

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(query, (ticker.upper(),))

    row = cur.fetchone()

    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Company not found")

    return {key: None if pd.isna(value) else value for key, value in dict(row).items()}


@router.get("/companies/{ticker}/pl")
def company_profit_loss(
    ticker: str,
    from_year: int | None = None,
    to_year: int | None = None,
):

    company_id = get_company_id(ticker)

    query = """
    SELECT *
    FROM profitandloss
    WHERE company_id = ?
    """

    params = [company_id]

    if from_year is not None:
        query += " AND year >= ?"
        params.append(from_year)

    if to_year is not None:
        query += " AND year <= ?"
        params.append(to_year)

    query += " ORDER BY year"

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return sanitize_df(df).to_dict("records")


@router.get("/companies/{ticker}/bs")
def company_balance_sheet(
    ticker: str,
    from_year: int | None = None,
    to_year: int | None = None,
):
    company_id = get_company_id(ticker)
    query = """
    SELECT *
    FROM balancesheet
    WHERE company_id = ?
    """

    params = [company_id]

    if from_year is not None:
        query += " AND year >= ?"
        params.append(from_year)

    if to_year is not None:
        query += " AND year <= ?"
        params.append(to_year)

    query += " ORDER BY year"

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return sanitize_df(df).to_dict("records")


@router.get("/companies/{ticker}/cashflow")
def company_cash_flow(
    ticker: str,
    from_year: int | None = None,
    to_year: int | None = None,
):
    company_id = get_company_id(ticker)
    query = """
    SELECT *
    FROM cashflow
    WHERE company_id = ?
    """

    params = [company_id]

    if from_year is not None:
        query += " AND year >= ?"
        params.append(from_year)

    if to_year is not None:
        query += " AND year <= ?"
        params.append(to_year)

    query += " ORDER BY year"

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return sanitize_df(df).to_dict("records")


@router.get("/companies/{ticker}/ratios")
def company_ratios(
    ticker: str,
    year: int | None = None,
):

    company_id = get_company_id(ticker)

    query = """
    SELECT *
    FROM completed_financial_ratios
    WHERE company_id = ?
    """

    params = [company_id]

    if year is not None:
        query += " AND year = ?"
        params.append(year)

    query += " ORDER BY year"

    conn = get_connection()

    df = pd.read_sql(query, conn, params=params)

    conn.close()

    return sanitize_df(df).to_dict("records")


from pathlib import Path

from fastapi.responses import FileResponse

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@router.get("/companies/{ticker}/tearsheet")
def tearsheet(ticker: str):

    pdf = PROJECT_ROOT / "reports" / "tearsheets" / f"{ticker.upper()}_tearsheet.pdf"

    if not pdf.exists():
        raise HTTPException(status_code=404, detail="Tearsheet not found")

    return FileResponse(path=pdf, media_type="application/pdf", filename=pdf.name)
