import sqlite3
import pandas as pd

conn = sqlite3.connect("db/nifty100.db")

companies = [
    "TCS",
    "INFY",
    "RELIANCE",
    "HDFCBANK",
    "ITC"
]

for company in companies:

    print("\n" + "=" * 50)
    print(company)
    print("=" * 50)

    pnl = pd.read_sql_query(
        f"""
        SELECT company_id, year
        FROM profitandloss
        WHERE company_id='{company}'
        ORDER BY year
        """,
        conn
    )

    print(pnl)

conn.close()