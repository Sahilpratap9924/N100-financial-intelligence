from src.etl.normaliser import normalize_ticker, normalize_year

# ---------- normalize_year tests ----------


def test_year_fy20():
    assert normalize_year("FY20") == 2020


def test_year_fy21():
    assert normalize_year("FY21") == 2021


def test_year_fy22():
    assert normalize_year("FY22") == 2022


def test_year_fy23():
    assert normalize_year("FY23") == 2023


def test_year_fy24():
    assert normalize_year("FY24") == 2024


def test_year_range_2019_20():
    assert normalize_year("2019-20") == 2020


def test_year_range_2020_21():
    assert normalize_year("2020-21") == 2021


def test_year_range_2021_22():
    assert normalize_year("2021-22") == 2022


def test_year_range_2022_23():
    assert normalize_year("2022-23") == 2023


def test_year_range_2023_24():
    assert normalize_year("2023-24") == 2024


def test_year_string_2020():
    assert normalize_year("2020") == 2020


def test_year_string_2021():
    assert normalize_year("2021") == 2021


def test_year_string_2022():
    assert normalize_year("2022") == 2022


def test_year_string_2023():
    assert normalize_year("2023") == 2023


def test_year_string_2024():
    assert normalize_year("2024") == 2024


def test_year_integer():
    assert normalize_year(2023) == 2023


def test_year_spaces():
    assert normalize_year(" 2023 ") == 2023


def test_year_fy_with_spaces():
    assert normalize_year(" FY23 ") == 2023


def test_year_range_spaces():
    assert normalize_year(" 2022-23 ") == 2023


def test_year_none():
    assert normalize_year(None) is None


# ---------- normalize_ticker tests ----------


def test_ticker_tcs():
    assert normalize_ticker("tcs") == "TCS"


def test_ticker_infy():
    assert normalize_ticker("infy") == "INFY"


def test_ticker_hdfc():
    assert normalize_ticker("hdfcbank") == "HDFCBANK"


def test_ticker_uppercase():
    assert normalize_ticker("TCS") == "TCS"


def test_ticker_mixed_case():
    assert normalize_ticker("TcS") == "TCS"


def test_ticker_tcs_ns():
    assert normalize_ticker("TCS.NS") == "TCS"


def test_ticker_infy_ns():
    assert normalize_ticker("INFY.NS") == "INFY"


def test_ticker_lower_ns():
    assert normalize_ticker("infy.ns") == "INFY"


def test_ticker_hdfc_ns():
    assert normalize_ticker("hdfcbank.ns") == "HDFCBANK"


def test_ticker_spaces():
    assert normalize_ticker(" tcs ") == "TCS"


def test_ticker_spaces_ns():
    assert normalize_ticker(" tcs.ns ") == "TCS"


def test_ticker_reliance():
    assert normalize_ticker("reliance") == "RELIANCE"


def test_ticker_itc():
    assert normalize_ticker("itc") == "ITC"


def test_ticker_sbin():
    assert normalize_ticker("sbin") == "SBIN"


def test_ticker_none():
    assert normalize_ticker(None) is None
