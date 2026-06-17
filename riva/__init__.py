"""RIVA - Risk-adjusted Value Analytics.

This package contains a small synthetic educational simulator for
risk-adjusted pricing context. Formulas are simplified. It is not investment
advice, not a bank production model, and not based on real bank data,
employer data, confidential information, or proprietary assumptions.
"""

from riva.dq_checks import run_data_quality_checks
from riva.flowcharts import PRICE_CALIBRATION_DOT, RAROC_FORMULA_DOT
from riva.memo_generator import generate_stakeholder_memo
from riva.pricing_decomposition import calculate_pricing_decomposition
from riva.raroc import calculate_raroc
from riva.raroc_variants import (
    calculate_ex_ante_raroc,
    calculate_ex_post_projected_raroc,
    calculate_realized_raroc,
)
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

__all__ = [
    "SCENARIOS",
    "PRICE_CALIBRATION_DOT",
    "RAROC_FORMULA_DOT",
    "apply_agriculture_margin_scenario",
    "apply_cre_lgd_shock",
    "apply_ftp_funding_cost_shock",
    "apply_low_raroc_pricing_uplift",
    "apply_sme_pd_shock",
    "calculate_ex_ante_raroc",
    "calculate_ex_post_projected_raroc",
    "calculate_pricing_decomposition",
    "calculate_raroc",
    "calculate_realized_raroc",
    "compare_scenario",
    "generate_synthetic_portfolio",
    "generate_stakeholder_memo",
    "run_data_quality_checks",
]
