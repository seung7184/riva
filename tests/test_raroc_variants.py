import pandas as pd

from riva.raroc_variants import (
    calculate_ex_ante_raroc,
    calculate_ex_post_projected_raroc,
    calculate_realized_raroc,
)


def _portfolio() -> pd.DataFrame:
    return pd.DataFrame(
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


def test_raroc_variants_label_educational_variant_outputs():
    ex_ante = calculate_ex_ante_raroc(_portfolio())
    ex_post = calculate_ex_post_projected_raroc(_portfolio())
    realized = calculate_realized_raroc(_portfolio())

    assert ex_ante.loc[0, "raroc_variant"] == "Ex-ante"
    assert ex_post.loc[0, "raroc_variant"] == "Ex-post projected"
    assert realized.loc[0, "raroc_variant"] == "Realized illustrative"
    assert ex_post.loc[0, "pd"] > ex_ante.loc[0, "pd"]
    assert "realized_loss" in realized.columns
