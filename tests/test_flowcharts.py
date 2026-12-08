from riva.flowcharts import PRICE_CALIBRATION_DOT, RAROC_FORMULA_DOT


def test_flowchart_dot_strings_contain_required_nodes():
    combined = f"{PRICE_CALIBRATION_DOT}\n{RAROC_FORMULA_DOT}"

    for node in [
        "Synthetic Portfolio",
        "Advisory Data Quality Checks",
        "RAROC Calculation",
        "Pricing Decomposition",
        "Stakeholder Memo",
        "RAROC",
        "Pricing Gap",
    ]:
        assert node in combined


def test_workflow_does_not_depict_data_quality_as_a_blocking_gate():
    assert "portfolio -> analytics" in PRICE_CALIBRATION_DOT
    assert "portfolio -> dq" in PRICE_CALIBRATION_DOT
    assert "dq -> analytics" not in PRICE_CALIBRATION_DOT
    assert "Data Quality Gate" not in PRICE_CALIBRATION_DOT


def test_pricing_and_raroc_are_separate_calculations():
    assert "net_return -> raroc" in RAROC_FORMULA_DOT
    assert "target -> required" in RAROC_FORMULA_DOT
    assert "raroc -> required" not in RAROC_FORMULA_DOT
