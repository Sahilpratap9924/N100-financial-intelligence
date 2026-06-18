import sys
import sqlite3
import pandas as pd
from pathlib import Path


try:
    from src.etl.normaliser import (
        normalize_year,
        normalize_ticker
    )

    from src.etl.validator import (
        DataValidator
    )
except ModuleNotFoundError:
    project_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(project_root))

    from src.etl.normaliser import (
        normalize_year,
        normalize_ticker
    )

    from src.etl.validator import (
        DataValidator
    )

DB_PATH = "db/nifty100.db"


def prepare_database():

    db_path = Path(DB_PATH)

    if db_path.exists():
        db_path.unlink()


def get_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    return conn

def create_schema(conn):

    with open(
        "db/schema.sql",
        "r",
        encoding="utf-8"
    ) as f:

        sql = f.read()

    conn.executescript(sql)

    conn.commit()

def remove_duplicate_company_year(df, table_name):

    if (
        "company_id" in df.columns
        and "year" in df.columns
    ):

        before = len(df)

        df = df.drop_duplicates(
            subset=["company_id", "year"]
        )

        after = len(df)

        print(
            f"{table_name}: removed {before-after} duplicates"
        )

    return df

def filter_valid_company_ids(df, table_name):

    if "company_id" not in df.columns:
        return df

    companies_df = pd.read_excel(
        "data/raw/companies.xlsx",
        header=1
    )

    valid_ids = set(
        companies_df["id"]
        .astype(str)
        .str.upper()
    )

    invalid_df = df[
        ~df["company_id"]
        .astype(str)
        .str.upper()
        .isin(valid_ids)
    ]

    invalid_ids = (
        invalid_df["company_id"]
        .drop_duplicates()
        .tolist()
    )

    if invalid_ids:

        print(
            f"\n{table_name.upper()} INVALID IDS:"
        )

        print(invalid_ids)

    before = len(df)

    df = df[
        df["company_id"]
        .astype(str)
        .str.upper()
        .isin(valid_ids)
    ]

    after = len(df)

    print(
        f"{table_name}: removed {before-after} invalid rows"
    )

    return df

def load_table(
    conn,
    file_path,
    table_name
):

    df = read_excel(file_path)

    df = normalize_dataframe(df)
    df = remove_duplicate_company_year(
        df,
        table_name
    )

    df = filter_valid_company_ids(
        df,
        table_name
    )

    if table_name == "sectors":

        df = df.drop(
            columns=["id"]
        )

    df.to_sql(
        table_name,
        conn,
        if_exists="append",
        index=False
    )

    return len(df)

def read_excel(path):

    file_name = Path(path).name

    supplementary = [
        "sectors.xlsx",
        "stock_prices.xlsx",
        "market_cap.xlsx",
        "financial_ratios.xlsx",
        "peer_groups.xlsx"
    ]

    if file_name in supplementary:
        return pd.read_excel(path, header=0)

    return pd.read_excel(path, header=1)

def normalize_dataframe(df):

    if "company_id" in df.columns:
        df["company_id"] = df["company_id"].apply(
            normalize_ticker
        )

    if "year" in df.columns:
        df["year"] = df["year"].apply(
            normalize_year
        )

    return df
   
    
def main():
    audit_rows = []
    validator = DataValidator()

    prepare_database()

    conn = get_connection()

    create_schema(conn)

    rows=load_table(
        conn,
        "data/raw/companies.xlsx",
        "companies"
    )
    audit_rows.append({
    "table_name": "companies",
    "rows_loaded": rows,
    "rows_rejected": 0
   })

    rows=load_table(
        conn,
        "data/raw/profitandloss.xlsx",
        "profitandloss"
    )
    audit_rows.append({
    "table_name": "profitandloss",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/balancesheet.xlsx",
        "balancesheet"
    )
    audit_rows.append({
    "table_name": "balancesheet",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/cashflow.xlsx",
        "cashflow"
    )
    audit_rows.append({
    "table_name": "cashflow",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/analysis.xlsx",
        "analysis"
    )
    audit_rows.append({
    "table_name": "analysis",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/documents.xlsx",
        "documents"
    )
    audit_rows.append({
    "table_name": "documents",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/prosandcons.xlsx",
        "prosandcons"
    )
    audit_rows.append({
    "table_name": "prosandcons",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/sectors.xlsx",
        "sectors"
    )
    audit_rows.append({
    "table_name": "sectors",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/stock_prices.xlsx",
        "stock_prices"
    )
    audit_rows.append({
    "table_name": "stock_prices",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/financial_ratios.xlsx",
        "financial_ratios"
    )
    audit_rows.append({
    "table_name": "financial_ratios",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
        conn,
        "data/raw/peer_groups.xlsx",
        "peer_groups"
    )
    audit_rows.append({
    "table_name": "peer_groups",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    rows=load_table(
    conn,
    "data/raw/market_cap.xlsx",
    "market_cap"
    )
    audit_rows.append({
    "table_name": "market_cap",
    "rows_loaded": rows,
    "rows_rejected": 0
    })

    validator.save_failures(
    "output/validation_failures.csv"
    )

    audit_df = pd.DataFrame(audit_rows)

    audit_df.to_csv(
        "output/load_audit.csv",
        index=False
    )

    conn.close()





if __name__ == "__main__":
    main()