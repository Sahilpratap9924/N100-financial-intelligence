import pandas as pd
from src.etl.validator import DataValidator


def test_dq01_duplicate_company_id():

    validator = DataValidator()

    df = pd.DataFrame({
        "id": ["TCS", "TCS"]
    })

    validator.validate_company_pk(df)

    failures = validator.get_failures()

    assert len(failures) == 1

def test_dq02_duplicate_company_year():

    validator = DataValidator()

    df = pd.DataFrame({
        "company_id": ["TCS", "TCS"],
        "year": ["2023", "2023"]
    })

    validator.validate_company_year_pk(
        df,
        "profitandloss"
    )

    failures = validator.get_failures()

    assert len(failures) == 1

def test_dq03_invalid_fk():

    validator = DataValidator()

    companies = pd.DataFrame({
        "id": ["TCS"]
    })

    pnl = pd.DataFrame({
        "company_id": ["ABC"]
    })

    validator.validate_fk(
        pnl,
        companies,
        "profitandloss"
    )

    failures = validator.get_failures()

    assert len(failures) == 1

def test_dq04_balance_sheet_mismatch():

    validator = DataValidator()

    df = pd.DataFrame({
        "company_id": ["TCS"],
        "total_assets": [1000],
        "total_liabilities": [800]
    })

    validator.validate_balance_sheet(df)

    failures = validator.get_failures()

    assert len(failures) == 1

def test_dq05_operating_profit():

    validator = DataValidator()

    df = pd.DataFrame({
        "company_id": ["TCS"],
        "sales": [100],
        "expenses": [50],
        "operating_profit": [20]
    })

    validator.validate_operating_profit(df)

    failures = validator.get_failures()

    assert len(failures) == 1

def test_dq06_negative_sales():

    validator = DataValidator()

    df = pd.DataFrame({
        "company_id": ["TCS"],
        "sales": [-100]
    })

    validator.validate_positive_sales(df)

    failures = validator.get_failures()

    assert len(failures) == 1

