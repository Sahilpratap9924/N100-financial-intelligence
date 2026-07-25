from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["Portfolio"])

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@router.get("/portfolio/stats")
def get_portfolio_stats():

    csv_path = PROJECT_ROOT / "output" / "portfolio_stats.csv"

    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="portfolio_stats.csv not found")

    df = pd.read_csv(csv_path)
    df = df.round(2)
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    df = df.replace([float("inf"), float("-inf")], None)

    return df.to_dict("records")
