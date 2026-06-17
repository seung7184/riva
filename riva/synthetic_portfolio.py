"""Synthetic portfolio generation for the RIVA learning MVP."""

from __future__ import annotations

import numpy as np
import pandas as pd


SECTORS = ["Agriculture", "CRE", "SME", "Healthcare", "Technology"]
PRODUCT_TYPES = ["Term Loan", "Revolving Credit", "Mortgage", "Equipment Finance"]


def _risk_band_from_pd(pd_value: float) -> str:
    """Map synthetic PD to a simple risk band for portfolio segmentation."""
    if pd_value < 0.015:
        return "Low"
    if pd_value < 0.04:
        return "Medium"
    return "High"


def generate_synthetic_portfolio(
    rows: int = 500,
    seed: int = 42,
    source_date: str = "2026-01-31",
) -> pd.DataFrame:
    """Create a deterministic synthetic credit portfolio.

    Every field is invented for educational use. The distributions are simple
    illustrative assumptions, not bank calibration assumptions.
    """
    rng = np.random.default_rng(seed)

    sectors = rng.choice(SECTORS, size=rows, p=[0.20, 0.20, 0.25, 0.20, 0.15])
    product_types = rng.choice(PRODUCT_TYPES, size=rows)

    # EAD is exposure at default: the synthetic amount exposed if default occurs.
    ead = rng.lognormal(mean=13.1, sigma=0.65, size=rows).round(2)

    # PD is probability of default. It is intentionally simple and synthetic.
    pd_values = rng.uniform(0.004, 0.075, size=rows).round(4)

    # LGD is loss given default: the share of exposure lost after recoveries.
    lgd = rng.uniform(0.20, 0.60, size=rows).round(4)

    # Margin is the annual lending spread in basis points.
    margin_bps = rng.uniform(80, 280, size=rows).round(1)

    # Fee income is extra synthetic income outside spread margin.
    fee_income = (ead * rng.uniform(0.0005, 0.0040, size=rows)).round(2)

    # Capital allocated is simplified risk capital assigned to support exposure.
    capital_ratio = np.where(pd_values < 0.015, 0.06, np.where(pd_values < 0.04, 0.09, 0.12))
    capital_allocated = (ead * capital_ratio).round(2)

    portfolio = pd.DataFrame(
        {
            # Synthetic client identifier. It does not refer to a real customer.
            "client_id": [f"SYN-{i:05d}" for i in range(1, rows + 1)],
            # Sector supports simple portfolio segmentation and scenario analysis.
            "sector": sectors,
            # Product type describes the synthetic lending product.
            "product_type": product_types,
            "ead": ead,
            "pd": pd_values,
            "lgd": lgd,
            "margin_bps": margin_bps,
            "fee_income": fee_income,
            "capital_allocated": capital_allocated,
            # Risk band is a readable grouping derived from synthetic PD.
            "risk_band": [_risk_band_from_pd(value) for value in pd_values],
            # Source date represents the synthetic data snapshot date.
            "source_date": source_date,
            # Phase 1 uses a simple flag only; data-quality checks come later.
            "data_quality_flag": "Synthetic educational record",
        }
    )

    return portfolio
