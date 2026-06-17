import pandas as pd

from riva.raroc import calculate_raroc
from riva.scenarios import (
    SCENARIOS,
    apply_agriculture_margin_scenario,
    apply_cre_lgd_shock,
    apply_ftp_funding_cost_shock,
    apply_low_raroc_pricing_uplift,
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
                "product_type": "Term Loan",
                "outstanding": 1_000_000.0,
                "limit": 1_000_000.0,
                "headroom": 0.0,
                "ead": 1_000_000.0,
                "ead_1y": 1_000_000.0,
                "pd": 0.02,
                "lgd": 0.40,
                "margin_bps": 100.0,
                "fee_income": 0.0,
                "credit_fee_bps": 0.0,
                "commitment_fee_bps": 0.0,
                "guarantee_fee_bps": 0.0,
                "cross_sell_income": 0.0,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
            }
        ]
    )

    comparison = compare_scenario(portfolio, apply_agriculture_margin_scenario)

    assert comparison.loc["total_income", "after"] == 12_500.0
    assert comparison.loc["total_income", "delta"] == 2_500.0
    assert comparison.loc["funding_cost", "before"] == 5_000.0
    assert comparison.loc["operating_cost", "before"] == 2_000.0
    assert comparison.loc["below_hurdle_exposure", "before"] == 1_000_000.0
    assert comparison.loc["below_hurdle_exposure", "after"] == 1_000_000.0


def test_generate_synthetic_portfolio_is_deterministic_for_fixed_seed():
    first = generate_synthetic_portfolio(rows=5, seed=123)
    second = generate_synthetic_portfolio(rows=5, seed=123)

    pd.testing.assert_frame_equal(first, second)


def test_calculate_raroc_can_feed_scenario_comparison_inputs():
    portfolio = generate_synthetic_portfolio(rows=10, seed=7)

    result = calculate_raroc(portfolio)

    assert {"expected_loss", "total_income", "risk_adjusted_return", "raroc"}.issubset(
        result.columns
    )


def test_allowed_scenarios_are_exactly_the_public_safe_set():
    assert list(SCENARIOS) == [
        "Agriculture +25 bps margin",
        "SME PD +10% relative shock",
        "CRE LGD +15% relative shock",
        "FTP +50 bps funding-cost shock",
        "Low-RAROC pricing uplift",
    ]


def test_ftp_and_low_raroc_scenarios_change_expected_fields():
    portfolio = generate_synthetic_portfolio(rows=30, seed=22)

    ftp_result = apply_ftp_funding_cost_shock(portfolio)
    uplift_result = apply_low_raroc_pricing_uplift(portfolio)

    assert (ftp_result["ftp_bps"] == portfolio["ftp_bps"] + 50.0).all()
    assert (uplift_result["margin_bps"] >= portfolio["margin_bps"]).all()
