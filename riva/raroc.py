"""Educational RAROC calculations for synthetic public-safe portfolios."""

from __future__ import annotations

import numpy as np
import pandas as pd


TERM_LOAN = "Term Loan"
REVOLVING_CREDIT_LINE = "Revolving Credit Line"
GUARANTEE = "Guarantee"


def _with_default_inputs(portfolio: pd.DataFrame) -> pd.DataFrame:
    result = portfolio.copy()
    if "product_type" not in result.columns:
        result["product_type"] = TERM_LOAN
    if "outstanding" not in result.columns:
        result["outstanding"] = result["ead"]
    if "limit" not in result.columns:
        result["limit"] = result["outstanding"]
    if "headroom" not in result.columns:
        result["headroom"] = result["limit"] - result["outstanding"]
    if "ead_1y" not in result.columns:
        result["ead_1y"] = result["ead"]
    if "pricing_capital" not in result.columns and "capital_allocated" in result.columns:
        result["pricing_capital"] = result["capital_allocated"]

    defaults = {
        "fee_income": 0.0,
        "credit_fee_bps": 0.0,
        "commitment_fee_bps": 0.0,
        "guarantee_fee_bps": 0.0,
        "cross_sell_income": 0.0,
        "ftp_bps": 0.0,
        "operating_cost_bps": 0.0,
        "tax_rate": 0.0,
        "pricing_capital": np.nan,
        "capital_scaling_factor": 1.0,
    }
    for column, default in defaults.items():
        if column not in result.columns:
            result[column] = default
    return result


def exposure_base_for_product(portfolio: pd.DataFrame) -> pd.Series:
    """Return product-specific exposure base for FTP, OpEx, and pricing."""
    product_type = portfolio["product_type"]
    return pd.Series(
        np.select(
            [
                product_type == TERM_LOAN,
                product_type == REVOLVING_CREDIT_LINE,
                product_type == GUARANTEE,
            ],
            [
                portfolio["outstanding"],
                portfolio["ead_1y"],
                portfolio["ead_1y"],
            ],
            default=portfolio["ead_1y"],
        ),
        index=portfolio.index,
        dtype="float64",
    )


def calculate_raroc(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Add simplified public-safe RAROC fields to a synthetic portfolio.

    Taxes are applied only to positive pre-tax return:
    ``tax_cost = max(pre_tax_return, 0) * tax_rate``. This educational choice
    avoids modeling tax credits on losses and keeps negative examples readable.
    If capital required is zero or missing, RAROC is returned as NaN so data
    quality checks can flag the row.
    """
    result = _with_default_inputs(portfolio)

    result["capital_required"] = (
        result["pricing_capital"] * result["capital_scaling_factor"]
    )
    result["exposure_base"] = exposure_base_for_product(result)
    result["spread_income"] = np.where(
        result["product_type"] == GUARANTEE,
        0.0,
        result["outstanding"] * result["margin_bps"] / 10_000,
    )
    result["commitment_fee_income"] = np.where(
        result["product_type"] == REVOLVING_CREDIT_LINE,
        result["headroom"] * result["commitment_fee_bps"] / 10_000,
        0.0,
    )
    result["guarantee_fee_income"] = np.where(
        result["product_type"] == GUARANTEE,
        result["limit"] * result["guarantee_fee_bps"] / 10_000,
        0.0,
    )
    result["credit_fee_income"] = result["ead_1y"] * result["credit_fee_bps"] / 10_000
    result["total_fee_income"] = (
        result["fee_income"]
        + result["commitment_fee_income"]
        + result["guarantee_fee_income"]
        + result["credit_fee_income"]
    )
    result["total_income"] = (
        result["spread_income"] + result["total_fee_income"] + result["cross_sell_income"]
    )
    result["funding_cost"] = result["exposure_base"] * result["ftp_bps"] / 10_000
    result["operating_cost"] = (
        result["exposure_base"] * result["operating_cost_bps"] / 10_000
    )
    result["expected_loss"] = result["pd"] * result["lgd"] * result["ead_1y"]
    result["pre_tax_return"] = (
        result["total_income"]
        - result["funding_cost"]
        - result["operating_cost"]
        - result["expected_loss"]
    )
    result["tax_cost"] = result["pre_tax_return"].clip(lower=0) * result["tax_rate"]
    result["risk_adjusted_return"] = result["pre_tax_return"] - result["tax_cost"]

    valid_capital = result["capital_required"].notna() & (result["capital_required"] > 0)
    result["raroc"] = np.nan
    result.loc[valid_capital, "raroc"] = (
        result.loc[valid_capital, "risk_adjusted_return"]
        / result.loc[valid_capital, "capital_required"]
    )

    # Backward-compatible aliases for older notebooks or screenshots.
    result["gross_income"] = result["spread_income"]
    result["risk_adjusted_income"] = result["risk_adjusted_return"]
    result["capital_allocated"] = result["capital_required"]

    return result
