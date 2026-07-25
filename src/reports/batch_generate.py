import sqlite3
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.reports.tearsheet import create_tearsheet

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

conn = sqlite3.connect(DB_PATH)

companies = pd.read_sql(
    "SELECT id FROM companies ORDER BY id",
    conn,
)

conn.close()

success = 0
failed = []

for company in companies["id"]:

    try:

        print(f"Generating {company}...")

        create_tearsheet(company)

        success += 1

    except Exception as e:

        print(f"Failed : {company}")

        failed.append(
            {
                "company_id": company,
                "error": str(e),
            }
        )

failed_df = pd.DataFrame(failed)

failed_df.to_csv(
    PROJECT_ROOT / "reports" / "failed_reports.csv",
    index=False,
)

print("=" * 40)
print(f"Reports Generated : {success}")
print(f"Failed : {len(failed)}")
print("=" * 40)
