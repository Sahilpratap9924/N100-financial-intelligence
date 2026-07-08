from src.analytics.peer_report import get_fill_for_percentile


def test_percentile_fill_mapping_returns_expected_colors():
    green_fill = get_fill_for_percentile(0.8)
    yellow_fill = get_fill_for_percentile(0.5)
    red_fill = get_fill_for_percentile(0.1)

    assert green_fill.fgColor.rgb == "0090EE90"
    assert yellow_fill.fgColor.rgb == "00FFFF99"
    assert red_fill.fgColor.rgb == "00FF9999"
