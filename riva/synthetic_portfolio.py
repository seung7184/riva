"""Synthetic portfolio generation for the RIVA learning lab.

All rows are invented for public educational use. The distributions are simple
and deterministic by seed; they are not calibrated to any real institution.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


SECTORS = ["Agriculture", "CRE", "SME", "Healthcare", "Technology"]
PRODUCT_TYPES = ["Term Loan", "Revolving Credit Line", "Guarantee"]
TARIFF_OVERRIDE_TYPES = ["None", "Manual educational override", "Strategic educational cap"]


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

    The generated columns support a simplified RAROC and price-calibration
    workflow. Business meanings are intentionally plain: outstanding is drawn
    exposure, limit is committed exposure, headroom is undrawn capacity, EAD_1Y
    is a one-year expected exposure proxy, and capital_required is pricing
    capital scaled into a management-capital proxy.
    """
    rng = np.random.default_rng(seed)

    sectors = rng.choice(SECTORS, size=rows, p=[0.20, 0.20, 0.25, 0.20, 0.15])
    product_types = rng.choice(PRODUCT_TYPES, size=rows, p=[0.45, 0.35, 0.20])

    limit = rng.lognormal(mean=13.25, sigma=0.65, size=rows).round(2)
    term_util = rng.uniform(0.92, 1.00, size=rows)
    revolver_util = rng.uniform(0.25, 0.85, size=rows)
    guarantee_util = np.zeros(rows)
    utilization = np.select(
        [
            product_types == "Term Loan",
            product_types == "Revolving Credit Line",
            product_types == "Guarantee",
        ],
        [term_util, revolver_util, guarantee_util],
        default=0.75,
    ).round(4)
    outstanding = (limit * utilization).round(2)
    headroom = (limit - outstanding).round(2)

    # EAD is current default exposure; EAD_1Y is a forward-looking exposure proxy.
    ead = np.select(
        [
            product_types == "Term Loan",
            product_types == "Revolving Credit Line",
            product_types == "Guarantee",
        ],
        [
            outstanding,
            outstanding + 0.45 * headroom,
            0.50 * limit,
        ],
    ).round(2)
    ead_1y = np.select(
        [
            product_types == "Term Loan",
            product_types == "Revolving Credit Line",
            product_types == "Guarantee",
        ],
        [
            np.maximum(outstanding * rng.uniform(0.88, 0.98, size=rows), 0.0),
            np.minimum(limit, outstanding + rng.uniform(0.35, 0.65, size=rows) * headroom),
            limit * rng.uniform(0.35, 0.60, size=rows),
        ],
    ).round(2)

    pd_values = rng.uniform(0.004, 0.075, size=rows).round(4)
    lgd = rng.uniform(0.20, 0.60, size=rows).round(4)
    margin_bps = np.select(
        [
            product_types == "Term Loan",
            product_types == "Revolving Credit Line",
            product_types == "Guarantee",
        ],
        [
            rng.uniform(110, 320, size=rows),
            rng.uniform(80, 260, size=rows),
            rng.uniform(0, 40, size=rows),
        ],
    ).round(1)

    fee_income = (limit * rng.uniform(0.0002, 0.0025, size=rows)).round(2)
    credit_fee_bps = rng.uniform(0, 20, size=rows).round(1)
    commitment_fee_bps = np.where(
        product_types == "Revolving Credit Line",
        rng.uniform(15, 55, size=rows),
        0.0,
    ).round(1)
    guarantee_fee_bps = np.where(
        product_types == "Guarantee",
        rng.uniform(45, 140, size=rows),
        0.0,
    ).round(1)
    cross_sell_income = (limit * rng.uniform(0.0, 0.0015, size=rows)).round(2)
    ftp_bps = rng.uniform(35, 135, size=rows).round(1)
    operating_cost_bps = rng.uniform(12, 55, size=rows).round(1)
    tax_rate = rng.uniform(0.20, 0.30, size=rows).round(4)

    capital_ratio = np.where(pd_values < 0.015, 0.055, np.where(pd_values < 0.04, 0.085, 0.125))
    pricing_capital = (ead_1y * capital_ratio).round(2)
    capital_scaling_factor = rng.uniform(0.95, 1.25, size=rows).round(4)
    capital_required = (pricing_capital * capital_scaling_factor).round(2)
    raroc_target = rng.uniform(0.10, 0.16, size=rows).round(4)
    generic_tariff_bps = (ftp_bps + operating_cost_bps + pd_values * lgd * 10_000).round(1)
    booked_margin_bps = (margin_bps + rng.uniform(-20, 25, size=rows)).clip(min=0).round(1)
    tariff_override_type = rng.choice(TARIFF_OVERRIDE_TYPES, size=rows, p=[0.72, 0.20, 0.08])

    return pd.DataFrame(
        {
            "client_id": [f"SYN-{i:05d}" for i in range(1, rows + 1)],
            "sector": sectors,
            "product_type": product_types,
            "outstanding": outstanding,
            "limit": limit,
            "headroom": headroom,
            "utilization": utilization,
            "ead": ead,
            "ead_1y": ead_1y,
            "pd": pd_values,
            "lgd": lgd,
            "margin_bps": margin_bps,
            "fee_income": fee_income,
            "credit_fee_bps": credit_fee_bps,
            "commitment_fee_bps": commitment_fee_bps,
            "guarantee_fee_bps": guarantee_fee_bps,
            "cross_sell_income": cross_sell_income,
            "ftp_bps": ftp_bps,
            "operating_cost_bps": operating_cost_bps,
            "tax_rate": tax_rate,
            "pricing_capital": pricing_capital,
            "capital_scaling_factor": capital_scaling_factor,
            "capital_required": capital_required,
            "raroc_target": raroc_target,
            "generic_tariff_bps": generic_tariff_bps,
            "booked_margin_bps": booked_margin_bps,
            "tariff_override_type": tariff_override_type,
            "source_date": source_date,
            "data_quality_flag": "Synthetic educational record",
            "risk_band": [_risk_band_from_pd(value) for value in pd_values],
        }
    )
