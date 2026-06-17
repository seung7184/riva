import pandas as pd

from riva.raroc import calculate_raroc
from riva.scenarios import (
    apply_agriculture_margin_scenario,
    apply_cre_lgd_shock,
    apply_sme_pd_shock,
    compare_scenario,
)
from riva.synthetic_portfolio import generate_synthetic_portfolio


def test_agriculture_margin_scenario_changes_only_agriculture_rows():
    portfolio = pd.DataFrame(
        [
            {"sector": "Agriculture", "margin_bps": 100.0},
            {"sector": "SME", "margin_bps": 120.0},
            {"sector": "CRE", "margin_bps": 140.0},
        ]
    )

    result = apply_agriculture_margin_scenario(portfolio)

    assert result.loc[0, "margin_bps"] == 125.0
    assert result.loc[1, "margin_bps"] == 120.0
    assert result.loc[2, "margin_bps"] == 140.0


def test_sme_pd_shock_changes_only_sme_rows_by_relative_ten_percent():
    portfolio = pd.DataFrame(
        [
            {"sector": "SME", "pd": 0.0200},
            {"sector": "Agriculture", "pd": 0.0300},
        ]
    )

    result = apply_sme_pd_shock(portfolio)

    assert result.loc[0, "pd"] == 0.0220
    assert result.loc[1, "pd"] == 0.0300


def test_cre_lgd_shock_changes_only_cre_rows_by_relative_fifteen_percent():
    portfolio = pd.DataFrame(
        [
            {"sector": "CRE", "lgd": 0.4000},
            {"sector": "SME", "lgd": 0.5000},
        ]
    )

    result = apply_cre_lgd_shock(portfolio)

    assert result.loc[0, "lgd"] == 0.4600
    assert result.loc[1, "lgd"] == 0.5000


def test_compare_scenario_returns_before_after_metrics():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "Agriculture",
                "ead": 1_000_000.0,
                "pd": 0.02,
                "lgd": 0.40,
                "margin_bps": 100.0,
                "fee_income": 0.0,
                "capital_allocated": 100_000.0,
            }
        ]
    )

    comparison = compare_scenario(portfolio, apply_agriculture_margin_scenario)

    assert comparison.loc["total_ead", "before"] == 1_000_000.0
    assert comparison.loc["total_gross_income", "after"] == 12_500.0
    assert comparison.loc["total_gross_income", "delta"] == 2_500.0
    assert comparison.loc["below_hurdle_exposure", "before"] == 1_000_000.0
    assert comparison.loc["below_hurdle_exposure", "after"] == 1_000_000.0


def test_generate_synthetic_portfolio_is_deterministic_for_fixed_seed():
    first = generate_synthetic_portfolio(rows=5, seed=123)
    second = generate_synthetic_portfolio(rows=5, seed=123)

    pd.testing.assert_frame_equal(first, second)


def test_calculate_raroc_can_feed_scenario_comparison_inputs():
    portfolio = generate_synthetic_portfolio(rows=10, seed=7)

    result = calculate_raroc(portfolio)

    assert {"expected_loss", "gross_income", "risk_adjusted_income", "raroc"}.issubset(
        result.columns
    )
