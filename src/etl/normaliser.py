

def normalize_year(year):
    """
    Convert different year formats to a standard year.

    Examples:
    FY23      -> 2023
    2022-23   -> 2023
    2023      -> 2023
    Dec 2012  -> 2012
    Mar 2015  -> 2015
    """

    if year is None:
        return None

    year = str(year).strip()

    # FY23
    if year.startswith("FY"):
        return 2000 + int(year[2:])

    # 2022-23
    if "-" in year:
        parts = year.split("-")
        if parts[-1].isdigit():
            return 2000 + int(parts[-1])

    # Dec 2012 / Mar 2015
    parts = year.split()

    if len(parts) == 2 and parts[1].isdigit():
        return int(parts[1])

    # 2023
    if year.isdigit():
        return int(year)

    return year


def normalize_ticker(ticker):
    """
    Standardize stock ticker.
    Examples:
    tcs -> TCS
    TCS.NS -> TCS
    infy.ns -> INFY
    """

    if ticker is None:
        return None

    ticker = str(ticker).strip().upper()

    if ".NS" in ticker:
        ticker = ticker.replace(".NS", "")

    return ticker