"""Generate simple synthetic stakeholder memos for RIVA scenarios."""

from __future__ import annotations

import pandas as pd


def _metric(comparison: pd.DataFrame, metric: str, column: str) -> float:
    if metric not in comparison.index or column not in comparison.columns:
        return 0.0
    return float(comparison.loc[metric, column])


def generate_stakeholder_memo(
    scenario_name: str,
    comparison: pd.DataFrame,
    dq_summary: pd.DataFrame,
) -> str:
    """Return a generic markdown memo for a synthetic scenario comparison."""
    expected_loss_delta = _metric(comparison, "total_expected_loss", "delta")
    gross_income_delta = _metric(comparison, "total_gross_income", "delta")
    raroc_delta = _metric(comparison, "average_raroc", "delta")
    failed_dq_checks = int((dq_summary["failed_rows"] > 0).sum())

    return f"""# RIVA synthetic scenario memo

## Decision needed
Decide whether the `{scenario_name}` scenario is useful as an educational example for discussing simplified risk-adjusted pricing.

## Key finding
The scenario changes average RAROC by {raroc_delta:.2%} in this synthetic portfolio. This is a directional learning signal, not a recommendation.

## Main RAROC driver
The main driver is the scenario's mechanical change to the selected pricing or risk input, which then flows through expected loss, gross income, and capital-normalized RAROC.

## Expected loss impact
Expected loss changes by {expected_loss_delta:,.0f} in synthetic currency units.

## Income impact
Gross income changes by {gross_income_delta:,.0f} in synthetic currency units.

## Data quality caveat
The data-quality summary shows {failed_dq_checks} checks with at least one failed row. Review those caveats before interpreting the scenario.

## Recommendation
Use this memo to structure a learning discussion about assumptions, drivers, and communication of simplified RAROC outputs.

## Next action
Compare this scenario with the baseline and document which input change explains the movement in RAROC.

## Limitation disclaimer
RIVA is a synthetic educational simulator. It is not investment advice, not a bank production model, and not based on employer data, confidential information, or proprietary assumptions.
"""
