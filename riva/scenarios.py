"""Small synthetic scenario helpers for the RIVA learning lab."""

import pandas as pd

from riva.raroc import calculate_raroc


AGRICULTURE_MARGIN_INCREASE_BPS = 25.0
SME_PD_RELATIVE_SHOCK = 0.10
CRE_LGD_RELATIVE_SHOCK = 0.15
DEFAULT_RAROC_HURDLE = 0.10


def apply_agriculture_margin_scenario(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Increase margin by 25 bps for synthetic Agriculture exposures only.

    The scenario represents a simple sector-level pricing action. It does not
    model customer behavior, demand elasticity, credit migration, or real-world
    bank pricing governance.
    """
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
    ).round(4)
    return result


def apply_cre_lgd_shock(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Increase synthetic CRE LGD values by 15% relative, capped at 100%."""
    result = portfolio.copy()
    cre_rows = result["sector"] == "CRE"
    result.loc[cre_rows, "lgd"] = (
        result.loc[cre_rows, "lgd"] * (1 + CRE_LGD_RELATIVE_SHOCK)
    ).clip(upper=1.0).round(4)
    return result


def summarize_raroc_metrics(
    portfolio_with_raroc: pd.DataFrame,
    hurdle_rate: float = DEFAULT_RAROC_HURDLE,
) -> pd.Series:
    """Return compact portfolio metrics for scenario comparison."""
    below_hurdle = portfolio_with_raroc["raroc"] < hurdle_rate
    return pd.Series(
        {
            "total_ead": portfolio_with_raroc["ead"].sum(),
            "total_expected_loss": portfolio_with_raroc["expected_loss"].sum(),
            "total_gross_income": portfolio_with_raroc["gross_income"].sum(),
            "average_raroc": portfolio_with_raroc["raroc"].mean(),
            "below_hurdle_exposure": portfolio_with_raroc.loc[below_hurdle, "ead"].sum(),
        }
    )


def compare_scenario(
    portfolio: pd.DataFrame,
    scenario_function,
    hurdle_rate: float = DEFAULT_RAROC_HURDLE,
) -> pd.DataFrame:
    """Compare before/after RAROC metrics for a synthetic scenario function."""
    before = summarize_raroc_metrics(calculate_raroc(portfolio), hurdle_rate)
    after = summarize_raroc_metrics(
        calculate_raroc(scenario_function(portfolio)), hurdle_rate
    )
    return pd.DataFrame(
        {
            "before": before,
            "after": after,
            "delta": after - before,
        }
    )


SCENARIOS = {
    "Agriculture +25 bps margin": apply_agriculture_margin_scenario,
    "SME PD +10 percent relative shock": apply_sme_pd_shock,
    "CRE LGD +15 percent relative shock": apply_cre_lgd_shock,
}
