import pandas as pd

bs = pd.read_excel(
    "data/raw/balancesheet.xlsx",
    header=1
)

print(
    bs["company_id"]
    .dropna()
    .unique()
)