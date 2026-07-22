import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"
OUTPUT_DIR = PROJECT_ROOT / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)

kpis = pd.read_sql(
    "SELECT * FROM cashflow_kpis",
    conn
)

conn.close()

latest = (
    kpis
    .sort_values("year")
    .groupby("company_id")
    .tail(1)
)

distribution = (
    latest
    .groupby("capital_allocation_pattern")
    .size()
    .reset_index(name="company_count")
    .sort_values(
        "company_count",
        ascending=False
    )
)

distribution.to_csv(
    OUTPUT_DIR / "capital_allocation_distribution.csv",
    index=False
)

changes = []

for company, grp in kpis.groupby("company_id"):

    grp = grp.sort_values("year")

    if len(grp) < 2:
        continue

    previous = grp.iloc[-2]["capital_allocation_pattern"]
    current = grp.iloc[-1]["capital_allocation_pattern"]

    if previous != current:

        changes.append({

            "company_id": company,

            "previous_pattern": previous,

            "current_pattern": current

        })

changes = pd.DataFrame(changes)

changes.to_csv(
    OUTPUT_DIR / "pattern_changes.csv",
    index=False
)

print("\n======================")
print("Capital Allocation Report")
print("======================")

print("Companies :", latest["company_id"].nunique())
print("Distribution Categories :", len(distribution))
print("Pattern Changes :", len(changes))