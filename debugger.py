import sqlite3
import pandas as pd

conn = sqlite3.connect("db/nifty100.db")

print("MARKET CAP")
print(pd.read_sql("SELECT * FROM market_cap LIMIT 5", conn).columns.tolist())

print("SECTORS")
print(pd.read_sql("SELECT * FROM sectors LIMIT 5", conn).columns.tolist())

conn.close()