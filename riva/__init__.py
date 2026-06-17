"""RIVA - Risk-adjusted Value Analytics.

This package contains a small synthetic educational simulator for
risk-adjusted pricing context. It intentionally avoids real bank data,
employer-specific process names, and proprietary assumptions.
"""

from riva.raroc import calculate_raroc
from riva.scenarios import apply_agriculture_margin_scenario
from riva.synthetic_portfolio import generate_synthetic_portfolio

__all__ = [
    "apply_agriculture_margin_scenario",
    "calculate_raroc",
    "generate_synthetic_portfolio",
]
