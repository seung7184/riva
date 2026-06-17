"""Synthetic scenario helpers for the RIVA learning lab."""

from __future__ import annotations

import pandas as pd

from riva.pricing_decomposition import calculate_pricing_decomposition
from riva.raroc import calculate_raroc


AGRICULTURE_MARGIN_INCREASE_BPS = 25.0
SME_PD_RELATIVE_SHOCK = 0.10
CRE_LGD_RELATIVE_SHOCK = 0.15
FTP_FUNDING_COST_SHOCK_BPS = 50.0
LOW_RAROC_MARGIN_UPLIFT_BPS = 35.0
DEFAULT_RAROC_HURDLE = 0.10


def apply_agriculture_margin_scenario(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Increase margin by 25 bps for synthetic Agriculture exposures only."""
    result = portfolio.copy()
    agriculture_rows = result["sector"] == "Agriculture"
    result.loc[agriculture_rows, "margin_bps"] = (
        result.loc[agriculture_rows, "margin_bps"] + AGRICULTURE_MARGIN_INCREASE_BPS
    )
    return result


def apply_sme_pd_shock(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Increase synthetic SME PD values by 10% relative."""
    result = portfolio.copy()
    sme_rows = result["sector"] == "SME"
    result.loc[sme_rows, "pd"] = (
        result.loc[sme_rows, "pd"] * (1 + SME_PD_RELATIVE_SHOCK)
    ).clip(upper=1.0).round(4)
    return result


def apply_cre_lgd_shock(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Increase synthetic CRE LGD values by 15% relative, capped at 100%."""
    result = portfolio.copy()
    cre_rows = result["sector"] == "CRE"
    result.loc[cre_rows, "lgd"] = (
        result.loc[cre_rows, "lgd"] * (1 + CRE_LGD_RELATIVE_SHOCK)
    ).clip(upper=1.0).round(4)
    return result


def apply_ftp_funding_cost_shock(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Add a 50 bps FTP shock to every synthetic exposure."""
    result = portfolio.copy()
    result["ftp_bps"] = result["ftp_bps"] + FTP_FUNDING_COST_SHOCK_BPS
    return result


def apply_low_raroc_pricing_uplift(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Apply a simple margin uplift to below-target synthetic rows."""
    result = portfolio.copy()
    raroc = calculate_raroc(result)
    target = result.get("raroc_target", DEFAULT_RAROC_HURDLE)
    below_target = raroc["raroc"] < target
    result.loc[below_target, "margin_bps"] = (
        result.loc[below_target, "margin_bps"] + LOW_RAROC_MARGIN_UPLIFT_BPS
    )
    result.loc[below_target, "booked_margin_bps"] = (
        result.loc[below_target, "booked_margin_bps"] + LOW_RAROC_MARGIN_UPLIFT_BPS
    )
    return result


def summarize_raroc_metrics(
    portfolio_with_raroc: pd.DataFrame,
    hurdle_rate: float = DEFAULT_RAROC_HURDLE,
) -> pd.Series:
    """Return compact portfolio metrics for scenario comparison."""
    decomposition, _, _ = calculate_pricing_decomposition(portfolio_with_raroc)
    below_hurdle = decomposition["raroc"] < hurdle_rate
    return pd.Series(
        {
            "total_ead": decomposition["ead"].sum(),
            "total_exposure": decomposition["exposure_base"].sum(),
            "total_gross_income": decomposition["gross_income"].sum(),
            "total_income": decomposition["total_income"].sum(),
            "total_expected_loss": decomposition["expected_loss"].sum(),
            "funding_cost": decomposition["funding_cost"].sum(),
            "operating_cost": decomposition["operating_cost"].sum(),
            "expected_loss": decomposition["expected_loss"].sum(),
            "risk_adjusted_return": decomposition["risk_adjusted_return"].sum(),
            "capital_required": decomposition["capital_required"].sum(),
            "average_raroc": decomposition["raroc"].mean(),
            "below_hurdle_exposure": decomposition.loc[below_hurdle, "exposure_base"].sum(),
            "average_pricing_gap_bps": decomposition["pricing_gap_bps"].mean(),
        }
    )


def compare_scenario(
    portfolio: pd.DataFrame,
    scenario_function,
    hurdle_rate: float = DEFAULT_RAROC_HURDLE,
) -> pd.DataFrame:
    """Compare before/after metrics for a public-safe synthetic scenario."""
    before = summarize_raroc_metrics(calculate_raroc(portfolio), hurdle_rate)
    after = summarize_raroc_metrics(
        calculate_raroc(scenario_function(portfolio)), hurdle_rate
    )
    return pd.DataFrame({"before": before, "after": after, "delta": after - before})


def sector_scenario_ranking(
    portfolio: pd.DataFrame,
    scenario_function,
) -> pd.DataFrame:
    """Return sector-level RAROC and return impact for a synthetic scenario."""
    before = calculate_raroc(portfolio)
    after = calculate_raroc(scenario_function(portfolio))
    ranking = (
        before.groupby("sector", as_index=False)
        .agg(
            base_raroc=("raroc", "mean"),
            base_risk_adjusted_return=("risk_adjusted_return", "sum"),
        )
        .merge(
            after.groupby("sector", as_index=False).agg(
                scenario_raroc=("raroc", "mean"),
                scenario_risk_adjusted_return=("risk_adjusted_return", "sum"),
            ),
            on="sector",
        )
    )
    ranking["raroc_change"] = ranking["scenario_raroc"] - ranking["base_raroc"]
    ranking["risk_adjusted_return_impact"] = (
        ranking["scenario_risk_adjusted_return"]
        - ranking["base_risk_adjusted_return"]
    )
    return ranking.sort_values("risk_adjusted_return_impact", ascending=False)


SCENARIOS = {
    "Agriculture +25 bps margin": apply_agriculture_margin_scenario,
    "SME PD +10% relative shock": apply_sme_pd_shock,
    "CRE LGD +15% relative shock": apply_cre_lgd_shock,
    "FTP +50 bps funding-cost shock": apply_ftp_funding_cost_shock,
    "Low-RAROC pricing uplift": apply_low_raroc_pricing_uplift,
}
