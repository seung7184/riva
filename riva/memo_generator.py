"""Generate synthetic public-safe stakeholder memos for RIVA scenarios."""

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
    income_delta = _metric(comparison, "total_income", "delta")
    if income_delta == 0.0:
        income_delta = _metric(comparison, "total_gross_income", "delta")
    funding_delta = _metric(comparison, "funding_cost", "delta")
    operating_delta = _metric(comparison, "operating_cost", "delta")
    expected_loss_delta = _metric(comparison, "expected_loss", "delta")
    if expected_loss_delta == 0.0:
        expected_loss_delta = _metric(comparison, "total_expected_loss", "delta")
    rar_delta = _metric(comparison, "risk_adjusted_return", "delta")
    capital_delta = _metric(comparison, "capital_required", "delta")
    raroc_delta = _metric(comparison, "average_raroc", "delta")
    pricing_gap_delta = _metric(comparison, "average_pricing_gap_bps", "delta")
    failed_dq_checks = int((dq_summary["failed_rows"] > 0).sum())

    return f"""# RIVA synthetic scenario memo

## Decision context
Assess whether `{scenario_name}` is useful as a public-safe educational example for simplified RAROC and price-calibration discussion.

## Decision needed
Decide whether to use this synthetic scenario as an educational discussion example, not as a real pricing, lending, or investment action.

## Key finding
The scenario changes average RAROC by {raroc_delta:.2%} and risk-adjusted return by {rar_delta:,.0f} synthetic currency units. This is illustrative, not a recommendation.

## Main RAROC driver
The main driver is the scenario's mechanical change to a synthetic price, risk, funding, or utilization input. The effect then flows through income, cost, expected loss, capital, and pricing gap.

## Income impact
Total income changes by {income_delta:,.0f} synthetic currency units.

## Funding cost impact
Funding cost changes by {funding_delta:,.0f} synthetic currency units.

## Operating cost impact
Operating cost changes by {operating_delta:,.0f} synthetic currency units.

## Expected loss impact
Expected loss changes by {expected_loss_delta:,.0f} synthetic currency units.

## Capital impact
Capital required changes by {capital_delta:,.0f} synthetic currency units.

## Pricing gap
Average pricing gap changes by {pricing_gap_delta:,.1f} bps. Negative gaps mean booked synthetic price is below the simplified required price.

## Data quality caveat
The data-quality summary shows {failed_dq_checks} checks with at least one failed row. Review those caveats before interpreting the scenario.

## Recommendation
Use this memo to structure a learning discussion about assumptions, drivers, caveats, and communication of simplified RAROC outputs.

## Next action
Compare the scenario with the baseline and identify which synthetic input explains the movement.

## Monitoring / back-testing note
Compare expected utilization, fees, PD, LGD, funding cost, operating cost, and capital assumptions against later synthetic observations to understand which assumptions drive movement.

## Limitations and public-safety disclaimer
RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

## Limitation disclaimer
This memo is generic, educational, and synthetic. It is not a production decision memo.
"""
