from riva.flowcharts import PRICE_CALIBRATION_DOT, RAROC_FORMULA_DOT


def test_flowchart_dot_strings_contain_required_nodes():
    combined = f"{PRICE_CALIBRATION_DOT}\n{RAROC_FORMULA_DOT}"

    for node in [
        "Synthetic Portfolio",
        "Data Quality Gate",
        "RAROC Calculation",
        "Pricing Decomposition",
        "Stakeholder Memo",
        "RAROC",
        "Pricing Gap",
    ]:
        assert node in combined
