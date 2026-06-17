import pandas as pd

from riva.raroc import calculate_raroc


def test_calculate_raroc_adds_product_specific_economics():
    portfolio = pd.DataFrame(
        [
            {
                "product_type": "Term Loan",
                "outstanding": 1_000_000.0,
                "limit": 1_000_000.0,
                "headroom": 0.0,
                "ead": 1_000_000.0,
                "ead_1y": 1_000_000.0,
                "pd": 0.02,
                "lgd": 0.40,
                "margin_bps": 150.0,
                "fee_income": 2_000.0,
                "credit_fee_bps": 10.0,
                "commitment_fee_bps": 0.0,
                "guarantee_fee_bps": 0.0,
                "cross_sell_income": 500.0,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
            }
        ]
    )

    result = calculate_raroc(portfolio)

    row = result.iloc[0]
    assert row["expected_loss"] == 8_000.0
    assert row["spread_income"] == 15_000.0
    assert row["credit_fee_income"] == 1_000.0
    assert row["total_income"] == 18_500.0
    assert row["funding_cost"] == 5_000.0
    assert row["operating_cost"] == 2_000.0
    assert row["pre_tax_return"] == 3_500.0
    assert row["tax_cost"] == 875.0
    assert row["risk_adjusted_return"] == 2_625.0
    assert row["capital_required"] == 100_000.0
    assert row["raroc"] == 0.02625


def test_calculate_raroc_handles_revolver_and_guarantee_income():
    portfolio = pd.DataFrame(
        [
            {
                "product_type": "Revolving Credit Line",
                "outstanding": 400_000.0,
                "limit": 1_000_000.0,
                "headroom": 600_000.0,
                "ead": 700_000.0,
                "ead_1y": 650_000.0,
                "pd": 0.01,
                "lgd": 0.35,
                "margin_bps": 100.0,
                "fee_income": 500.0,
                "credit_fee_bps": 0.0,
                "commitment_fee_bps": 25.0,
                "guarantee_fee_bps": 0.0,
                "cross_sell_income": 0.0,
                "ftp_bps": 40.0,
                "operating_cost_bps": 10.0,
                "tax_rate": 0.20,
                "pricing_capital": 50_000.0,
                "capital_scaling_factor": 1.0,
            },
            {
                "product_type": "Guarantee",
                "outstanding": 0.0,
                "limit": 1_000_000.0,
                "headroom": 1_000_000.0,
                "ead": 500_000.0,
                "ead_1y": 450_000.0,
                "pd": 0.01,
                "lgd": 0.40,
                "margin_bps": 0.0,
                "fee_income": 250.0,
                "credit_fee_bps": 0.0,
                "commitment_fee_bps": 0.0,
                "guarantee_fee_bps": 80.0,
                "cross_sell_income": 0.0,
                "ftp_bps": 30.0,
                "operating_cost_bps": 15.0,
                "tax_rate": 0.20,
                "pricing_capital": 40_000.0,
                "capital_scaling_factor": 1.0,
            },
        ]
    )

    result = calculate_raroc(portfolio)

    revolver = result.iloc[0]
    guarantee = result.iloc[1]
    assert revolver["commitment_fee_income"] == 1_500.0
    assert revolver["total_income"] == 6_000.0
    assert revolver["exposure_base"] == 650_000.0
    assert guarantee["guarantee_fee_income"] == 8_000.0
    assert guarantee["spread_income"] == 0.0
    assert guarantee["total_income"] == 8_250.0
    assert guarantee["exposure_base"] == 450_000.0
