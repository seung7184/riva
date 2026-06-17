"""Simplified RAROC calculations for synthetic educational portfolios."""

import pandas as pd


def calculate_raroc(portfolio: pd.DataFrame) -> pd.DataFrame:
    """Add simplified risk-adjusted return fields to a portfolio.

    Required input fields:
    - pd: probability of default, expressed as a decimal such as 0.02 for 2%.
    - lgd: loss given default, expressed as a decimal such as 0.40 for 40%.
    - ead: exposure at default, the synthetic amount at risk if the client defaults.
    - margin_bps: annual lending margin in basis points; 100 bps equals 1%.
    - fee_income: non-margin income associated with the client or facility.
    - capital_allocated: synthetic capital assigned to absorb unexpected loss.
    """
    result = portfolio.copy()

    # Expected Loss is the average credit loss implied by PD, LGD, and exposure.
    result["expected_loss"] = result["pd"] * result["lgd"] * result["ead"]

    # Gross Income converts basis-point margin into currency income on exposure.
    result["gross_income"] = result["ead"] * result["margin_bps"] / 10_000

    # Risk-adjusted Income is income after subtracting expected credit losses.
    result["risk_adjusted_income"] = (
        result["gross_income"] + result["fee_income"] - result["expected_loss"]
    )

    # RAROC compares risk-adjusted income with the capital needed to support it.
    result["raroc"] = result["risk_adjusted_income"] / result["capital_allocated"]

    return result
