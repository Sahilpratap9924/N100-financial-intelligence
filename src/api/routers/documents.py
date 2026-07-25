import pandas as pd
from fastapi import APIRouter, HTTPException

from src.api.database import get_connection

router = APIRouter(tags=["Documents"])


def sanitize_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    return df.replace([float("inf"), float("-inf")], None)


@router.get("/documents")
def get_documents():

    conn = get_connection()

    query = """
    SELECT
        company_id,
        year,
        annual_report
    FROM documents
    ORDER BY company_id, year DESC
    """

    df = pd.read_sql(query, conn)

    conn.close()

    return sanitize_df(df).to_dict("records")


@router.get("/documents/{ticker}")
def get_company_documents(ticker: str):

    conn = get_connection()

    query = """
    SELECT
        company_id,
        year,
        annual_report
    FROM documents
    WHERE company_id = ?
    ORDER BY year DESC
    """

    df = pd.read_sql(query, conn, params=[ticker.upper()])

    conn.close()

    if df.empty:
        raise HTTPException(status_code=404, detail="No documents found")

    return sanitize_df(df).to_dict("records")
