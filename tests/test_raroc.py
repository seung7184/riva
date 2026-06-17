import pandas as pd

from riva.raroc import calculate_raroc


def test_calculate_raroc_adds_manual_expected_values():
    portfolio = pd.DataFrame(
        [
            {
                "ead": 1_000_000.0,
                "pd": 0.02,
                "lgd": 0.40,
                "margin_bps": 150.0,
                "fee_income": 2_000.0,
                "capital_allocated": 100_000.0,
            }
        ]
    )

    result = calculate_raroc(portfolio)

    row = result.iloc[0]
    assert row["expected_loss"] == 8_000.0
    assert row["gross_income"] == 15_000.0
    assert row["risk_adjusted_income"] == 9_000.0
    assert row["raroc"] == 0.09
