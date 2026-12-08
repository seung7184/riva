"""Educational RAROC variants for public-safe scenario explanation."""

from __future__ import annotations

import pandas as pd

from riva.raroc import calculate_raroc


def calculate_ex_ante_raroc(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Calculate expected RAROC using original synthetic pricing inputs."""
    result = calculate_raroc(portfolio)
    result["raroc_variant"] = "Ex-ante"
    return result


def calculate_ex_post_projected_raroc(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Calculate an updated forward-looking synthetic RAROC view."""
    projected = portfolio.copy()
    projected["pd"] = (projected["pd"] * 1.05).clip(upper=1.0)
    projected["lgd"] = (projected["lgd"] * 1.03).clip(upper=1.0)
    projected["ftp_bps"] = projected["ftp_bps"] + 10.0
    projected["operating_cost_bps"] = projected["operating_cost_bps"] + 3.0

    revolver_rows = projected["product_type"] == "Revolving Credit Line"
    projected.loc[revolver_rows, "outstanding"] = (
        projected.loc[revolver_rows, "outstanding"]
        + 0.05 * projected.loc[revolver_rows, "headroom"]
    )
    projected["headroom"] = projected["limit"] - projected["outstanding"]
    projected["utilization"] = projected["outstanding"] / projected["limit"]

    result = calculate_raroc(projected)
    result["raroc_variant"] = "Ex-post projected"
    return result


def calculate_realized_raroc(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Calculate an illustrative realized RAROC view from synthetic fields.

    If realized inputs are absent, this function creates deterministic
    illustrative realized fields from the expected values. These are not actual
    real-world observations and should only be used for learning.
    """
    expected = calculate_raroc(portfolio)
    result = expected.copy()
    if "realized_total_income" not in result.columns:
        result["realized_total_income"] = result["total_income"] * 0.98
    if "realized_funding_cost" not in result.columns:
        result["realized_funding_cost"] = result["funding_cost"] * 1.02
    if "realized_operating_cost" not in result.columns:
        result["realized_operating_cost"] = result["operating_cost"] * 1.01
    if "realized_loss" not in result.columns:
        result["realized_loss"] = result["expected_loss"] * 1.05
    if "realized_capital_required" not in result.columns:
        result["realized_capital_required"] = result["capital_required"]

    result["pre_tax_return"] = (
        result["realized_total_income"]
        - result["realized_funding_cost"]
        - result["realized_operating_cost"]
        - result["realized_loss"]
    )
    result["tax_cost"] = result["pre_tax_return"].clip(lower=0) * result["tax_rate"]
    result["risk_adjusted_return"] = result["pre_tax_return"] - result["tax_cost"]
    valid_capital = result["realized_capital_required"] > 0
    # Do not retain ex-ante RAROC when realized capital is invalid.
    result["raroc"] = float("nan")
    result.loc[valid_capital, "raroc"] = (
        result.loc[valid_capital, "risk_adjusted_return"]
        / result.loc[valid_capital, "realized_capital_required"]
    )
    result["raroc_variant"] = "Realized illustrative"
    return result
