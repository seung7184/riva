import pandas as pd

from riva.pricing_decomposition import calculate_pricing_decomposition


def test_pricing_decomposition_calculates_required_and_booked_price():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "SME",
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
                "raroc_target": 0.12,
                "booked_margin_bps": 160.0,
            }
        ]
    )

    row_level, summary, product_summary = calculate_pricing_decomposition(portfolio)

    row = row_level.iloc[0]
    assert row["funding_component_bps"] == 50.0
    assert row["operating_component_bps"] == 20.0
    assert row["risk_component_bps"] == 80.0
    assert row["capital_return_component_bps"] == 120.0
    assert row["required_price_bps"] == 270.0
    assert row["fee_equivalent_bps"] == 30.0
    assert row["booked_price_bps"] == 190.0
    assert row["pricing_gap_bps"] == -80.0
    assert summary.loc["portfolio", "total_exposure_base"] == 1_000_000.0
    assert product_summary.loc["Term Loan", "row_count"] == 1
