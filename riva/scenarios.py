"""Simple Phase 1 pricing scenario for the synthetic portfolio."""

import pandas as pd


AGRICULTURE_MARGIN_INCREASE_BPS = 25.0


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
