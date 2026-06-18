import pandas as pd


class DataValidator:

    def __init__(self):
        self.failures = []

    def add_failure(
        self,
        table,
        record_id,
        rule,
        severity,
        message
    ):
        self.failures.append({
            "table_name": table,
            "record_id": record_id,
            "rule_id": rule,
            "severity": severity,
            "message": message
        })

    def get_failures(self):
        return pd.DataFrame(self.failures)
    
    def validate_company_pk(self, df):

        duplicates = df[df["id"].duplicated()]

        for _, row in duplicates.iterrows():

            self.add_failure(
                "companies",
                row["id"],
                "DQ-01",
                "CRITICAL",
                "Duplicate company id"
            )

    def validate_company_year_pk(
        self,
        df,
        table_name
    ):

        duplicates = df[
            df.duplicated(
                subset=["company_id", "year"]
            )
        ]

        for _, row in duplicates.iterrows():

            self.add_failure(
                table_name,
                row["company_id"],
                "DQ-02",
                "CRITICAL",
                "Duplicate company/year"
            )

    def validate_fk(
        self,
        df,
        companies_df,
        table_name
    ):

        valid_ids = set(
            companies_df["id"]
        )

        invalid_rows = df[
            ~df["company_id"].isin(valid_ids)
        ]

        for _, row in invalid_rows.iterrows():

            self.add_failure(
                table_name,
                row["company_id"],
                "DQ-03",
                "CRITICAL",
                "Invalid company_id"
            )

    def validate_balance_sheet(self, df):

        for _, row in df.iterrows():

            assets = row["total_assets"]

            liabilities = row["total_liabilities"]

            if assets == 0:
                continue

            diff = abs(
                assets - liabilities
            )

            pct = diff / assets

            if pct > 0.01:

                self.add_failure(
                    "balancesheet",
                    row["company_id"],
                    "DQ-04",
                    "WARNING",
                    "Balance sheet mismatch"
                )

    def validate_operating_profit(
        self,
        df
    ):

        for _, row in df.iterrows():

            sales = row["sales"]

            expenses = row["expenses"]

            expected = sales - expenses

            actual = row["operating_profit"]

            if sales == 0:
                continue

            diff = abs(
                expected - actual
            )

            pct = diff / sales

            if pct > 0.01:

                self.add_failure(
                    "profitandloss",
                    row["company_id"],
                    "DQ-05",
                    "WARNING",
                    "Operating profit mismatch"
                )

    def validate_opm(self, df):

        for _, row in df.iterrows():

            sales = row["sales"]

            if sales == 0:
                continue

            calculated = (
                row["operating_profit"]
                / sales
            ) * 100

            diff = abs(
                calculated -
                row["opm_percentage"]
            )

            if diff > 1:

                self.add_failure(
                    "profitandloss",
                    row["company_id"],
                    "DQ-06",
                    "WARNING",
                    "OPM mismatch"
                )

    def validate_positive_sales(
        self,
        df
    ):

        invalid_rows = df[
            df["sales"] <= 0
        ]

        for _, row in invalid_rows.iterrows():

            self.add_failure(
                "profitandloss",
                row["company_id"],
                "DQ-07",
                "CRITICAL",
                "Sales must be positive"
            )

    def validate_tax_rate(
        self,
        df
    ):

        invalid_rows = df[
            (df["tax_percentage"] < 0)
            |
            (df["tax_percentage"] > 100)
        ]

        for _, row in invalid_rows.iterrows():

            self.add_failure(
                "profitandloss",
                row["company_id"],
                "DQ-08",
                "WARNING",
                "Invalid tax percentage"
            )

    def validate_eps_sign(
        self,
        df
    ):

        for _, row in df.iterrows():

            profit = row["net_profit"]

            eps = row["eps"]

            if profit > 0 and eps < 0:

                self.add_failure(
                    "profitandloss",
                    row["company_id"],
                    "DQ-09",
                    "WARNING",
                    "EPS sign mismatch"
                )

            if profit < 0 and eps > 0:

                self.add_failure(
                    "profitandloss",
                    row["company_id"],
                    "DQ-09",
                    "WARNING",
                    "EPS sign mismatch"
                )

    def validate_dividend_payout(
        self,
        df
    ):

        invalid_rows = df[
            (df["dividend_payout"] < 0)
            |
            (df["dividend_payout"] > 300)
        ]

        for _, row in invalid_rows.iterrows():

            self.add_failure(
                "profitandloss",
                row["company_id"],
                "DQ-10",
                "WARNING",
                "Invalid dividend payout"
            )

    def validate_net_cash_flow(
        self,
        df
    ):

        for _, row in df.iterrows():

            calculated = (
                row["operating_activity"]
                +
                row["investing_activity"]
                +
                row["financing_activity"]
            )

            actual = row["net_cash_flow"]

            diff = abs(
                calculated - actual
            )

            if diff > 10:

                self.add_failure(
                    "cashflow",
                    row["company_id"],
                    "DQ-11",
                    "WARNING",
                    "Net cash flow mismatch"
                )

    def validate_urls(
        self,
        df,
        column_name
    ):

        invalid_rows = df[
            ~df[column_name]
            .fillna("")
            .str.startswith(
                ("http://", "https://")
            )
        ]

        for _, row in invalid_rows.iterrows():

            self.add_failure(
                "documents",
                row["company_id"],
                "DQ-12",
                "CRITICAL",
                "Invalid URL"
            )

    def validate_year_coverage(
        self,
        df,
        table_name
    ):

        coverage = (
            df.groupby("company_id")
            ["year"]
            .nunique()
        )

        bad = coverage[
            coverage < 5
        ]

        for company in bad.index:

            self.add_failure(
                table_name,
                company,
                "DQ-13",
                "WARNING",
                "Less than 5 years coverage"
            )

    def validate_duplicate_ticker(
        self,
        df
    ):

        duplicates = df[
            df["id"].duplicated()
        ]

        for _, row in duplicates.iterrows():

            self.add_failure(
                "companies",
                row["id"],
                "DQ-14",
                "CRITICAL",
                "Duplicate ticker"
            )

    def validate_sector_mapping(
        self,
        companies_df,
        sectors_df
    ):
        
        sector_ids=set(
            sectors_df["company_id"]
        )

        for company in companies_df["id"]:

            if company not in sector_ids:

                self.add_failure(
                    "sectors",
                    company,
                    "DQ-15",
                    "CRITICAL",
                    "Missing sector mapping"
                )

    def validate_stock_prices(
        self,
        companies_df,
        prices_df
    ):
        
        price_ids=set(
            prices_df["company_id"]
        )

        for company in companies_df["id"]:

            if company not in price_ids:

                self.add_failure(
                    "stockprices",
                    company,
                    "DQ-16",
                    "CRITICAL",
                    "Missing stock price data"
                )

    def save_failures(
        self,
        path="output/validation_failures.csv"
    ):

        self.get_failures().to_csv(
            path,
            index=False
        )

    