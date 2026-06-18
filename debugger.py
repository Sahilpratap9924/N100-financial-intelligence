import sqlite3
import pandas as pd

conn = sqlite3.connect("db/nifty100.db")

df = pd.read_sql_query(
    """
    SELECT
        company_id,
        COUNT(DISTINCT year) as years_available
    FROM profitandloss
    GROUP BY company_id
    ORDER BY years_available
    """,
    conn
)

print(df.head(20))

print("\nCompanies with < 5 years:\n")

print(
    df[
        df["years_available"] < 5
    ]
)

conn.close()