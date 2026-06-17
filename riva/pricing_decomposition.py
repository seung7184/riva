"""Pricing decomposition helpers for the synthetic RIVA learning lab."""

from __future__ import annotations

import numpy as np
import pandas as pd

from riva.raroc import calculate_raroc


def _safe_bps(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = denominator.replace(0, np.nan)
    return numerator / denominator * 10_000


def calculate_pricing_decomposition(
    portfolio: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return row-level, portfolio, and product-level pricing decomposition.

    The output is educational and synthetic. It decomposes required price into
    funding, operating, risk, and capital-return components, then compares that
    required price with booked margin plus fee-equivalent income.
    """
    result = calculate_raroc(portfolio)
    exposure_base = result["exposure_base"]

    result["funding_component_bps"] = result["ftp_bps"]
    result["operating_component_bps"] = result["operating_cost_bps"]
    result["risk_component_bps"] = _safe_bps(result["expected_loss"], exposure_base)
    if "raroc_target" not in result.columns:
        result["raroc_target"] = 0.10
    if "booked_margin_bps" not in result.columns:
        result["booked_margin_bps"] = result["margin_bps"]
    result["capital_return_component_bps"] = _safe_bps(
        result["raroc_target"] * result["capital_required"], exposure_base
    )
    result["required_price_bps"] = (
        result["funding_component_bps"]
        + result["operating_component_bps"]
        + result["risk_component_bps"]
        + result["capital_return_component_bps"]
    )
    result["fee_equivalent_bps"] = _safe_bps(result["total_fee_income"], exposure_base)
    result["booked_price_bps"] = result["booked_margin_bps"] + result["fee_equivalent_bps"]
    result["pricing_gap_bps"] = result["booked_price_bps"] - result["required_price_bps"]

    summary = pd.DataFrame(
        {
            "row_count": [len(result)],
            "total_exposure_base": [result["exposure_base"].sum()],
            "total_income": [result["total_income"].sum()],
            "total_expected_loss": [result["expected_loss"].sum()],
            "weighted_required_price_bps": [
                np.average(
                    result["required_price_bps"].fillna(0),
                    weights=result["exposure_base"].clip(lower=0),
                )
                if result["exposure_base"].sum() > 0
                else np.nan
            ],
            "weighted_booked_price_bps": [
                np.average(
                    result["booked_price_bps"].fillna(0),
                    weights=result["exposure_base"].clip(lower=0),
                )
                if result["exposure_base"].sum() > 0
                else np.nan
            ],
            "average_pricing_gap_bps": [result["pricing_gap_bps"].mean()],
        },
        index=["portfolio"],
    )

    product_summary = (
        result.groupby("product_type")
        .agg(
            row_count=("product_type", "size"),
            total_exposure_base=("exposure_base", "sum"),
            total_income=("total_income", "sum"),
            average_raroc=("raroc", "mean"),
            average_pricing_gap_bps=("pricing_gap_bps", "mean"),
        )
        .sort_index()
    )

    return result, summary, product_summary
