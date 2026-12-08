import pandas as pd
import pytest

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


def test_realized_raroc_does_not_reuse_expected_return_for_invalid_capital():
    portfolio = pd.concat([_portfolio()] * 4, ignore_index=True)
    portfolio["realized_capital_required"] = [0.0, -1.0, float("nan"), 200_000.0]

    expected = calculate_ex_ante_raroc(portfolio)
    realized = calculate_realized_raroc(portfolio)

    assert (expected["raroc"] == 0.02625).all()
    assert realized.loc[:2, "raroc"].isna().all()
    assert realized.loc[3, "risk_adjusted_return"] == pytest.approx(1_957.5)
    assert realized.loc[3, "raroc"] == pytest.approx(1_957.5 / 200_000)


def test_realized_raroc_preserves_nonconsecutive_index_alignment():
    portfolio = pd.concat([_portfolio()] * 4, ignore_index=True)
    portfolio.index = [41, 7, 99, 12]
    portfolio["realized_capital_required"] = [0.0, 200_000.0, float("nan"), -1.0]
    portfolio.loc[7, "realized_total_income"] = 20_000.0
    portfolio.loc[[41, 99, 12], "realized_total_income"] = 18_130.0

    expected = calculate_ex_ante_raroc(portfolio)
    realized = calculate_realized_raroc(portfolio)

    pd.testing.assert_index_equal(realized.index, portfolio.index)
    assert (expected["raroc"] == 0.02625).all()
    assert realized.loc[[41, 99, 12], "raroc"].isna().all()
    assert realized.loc[7, "risk_adjusted_return"] == pytest.approx(3360.0)
    assert realized.loc[7, "raroc"] == pytest.approx(3360.0 / 200_000)
