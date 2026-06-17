"""Educational data-quality checks for synthetic RIVA portfolios."""

from __future__ import annotations

import pandas as pd


def _missing_mask(portfolio: pd.DataFrame, column: str) -> pd.Series:
    if column not in portfolio.columns:
        return pd.Series(True, index=portfolio.index)
    return portfolio[column].isna()


def _numeric_out_of_range(
    portfolio: pd.DataFrame,
    column: str,
    lower: float,
    upper: float,
) -> pd.Series:
    if column not in portfolio.columns:
        return pd.Series(False, index=portfolio.index)
    values = pd.to_numeric(portfolio[column], errors="coerce")
    return values.notna() & ((values < lower) | (values > upper))


def _negative_numeric(portfolio: pd.DataFrame, column: str) -> pd.Series:
    if column not in portfolio.columns:
        return pd.Series(False, index=portfolio.index)
    values = pd.to_numeric(portfolio[column], errors="coerce")
    return values.notna() & (values < 0)


def _duplicate_client_mask(portfolio: pd.DataFrame) -> pd.Series:
    if "client_id" not in portfolio.columns:
        return pd.Series(False, index=portfolio.index)
    return portfolio["client_id"].duplicated(keep=False)


def _stale_source_date_mask(
    portfolio: pd.DataFrame,
    as_of_date: str,
    stale_days: int,
) -> pd.Series:
    if "source_date" not in portfolio.columns:
        return pd.Series(False, index=portfolio.index)
    source_dates = pd.to_datetime(portfolio["source_date"], errors="coerce")
    cutoff = pd.Timestamp(as_of_date) - pd.Timedelta(days=stale_days)
    return source_dates.notna() & (source_dates < cutoff)


def _record(
    check_name: str,
    severity: str,
    failed_rows: int,
    business_risk: str,
    recommendation: str,
) -> dict:
    return {
        "check_name": check_name,
        "severity": severity,
        "failed_rows": int(failed_rows),
        "business_risk": business_risk,
        "recommendation": recommendation,
    }


def run_data_quality_checks(
    portfolio: pd.DataFrame,
    as_of_date: str = "2026-02-15",
    stale_days: int = 90,
) -> pd.DataFrame:
    """Run simple data-quality checks on a synthetic portfolio.

    The checks are intentionally lightweight and educational. They highlight
    inputs that could distort simplified RAROC outputs without claiming to be a
    production data-quality framework.
    """
    checks = [
        (
            "Missing PD",
            "High",
            _missing_mask(portfolio, "pd"),
            "Missing probability of default can understate or block expected loss.",
            "Confirm PD completeness before interpreting RAROC.",
        ),
        (
            "Missing LGD",
            "High",
            _missing_mask(portfolio, "lgd"),
            "Missing loss-given-default can distort expected loss.",
            "Confirm LGD completeness before scenario analysis.",
        ),
        (
            "Missing EAD",
            "High",
            _missing_mask(portfolio, "ead"),
            "Missing exposure can omit risk and income from totals.",
            "Confirm exposure completeness for every synthetic record.",
        ),
        (
            "Missing sector",
            "Medium",
            _missing_mask(portfolio, "sector"),
            "Missing sector prevents segment-level scenarios.",
            "Assign a synthetic sector before comparing scenarios.",
        ),
        (
            "LGD out of range",
            "High",
            _numeric_out_of_range(portfolio, "lgd", 0.0, 1.0),
            "LGD outside 0-100% can create misleading expected loss.",
            "Review LGD values and keep them between 0 and 1.",
        ),
        (
            "PD out of range",
            "High",
            _numeric_out_of_range(portfolio, "pd", 0.0, 1.0),
            "PD outside 0-100% can create misleading expected loss.",
            "Review PD values and keep them between 0 and 1.",
        ),
        (
            "Negative EAD",
            "High",
            _negative_numeric(portfolio, "ead"),
            "Negative exposure can reverse portfolio risk totals.",
            "Review exposure signs and use non-negative EAD.",
        ),
        (
            "Missing margin_bps",
            "Medium",
            _missing_mask(portfolio, "margin_bps"),
            "Missing margin blocks gross income calculation.",
            "Confirm margin inputs before pricing interpretation.",
        ),
        (
            "Duplicate client_id",
            "Medium",
            _duplicate_client_mask(portfolio),
            "Duplicate synthetic clients can double-count exposure.",
            "Review duplicate identifiers before aggregating results.",
        ),
        (
            "Stale source_date",
            "Low",
            _stale_source_date_mask(portfolio, as_of_date, stale_days),
            "Older snapshots may not reflect the intended scenario baseline.",
            "Refresh or label the synthetic snapshot date before presenting.",
        ),
    ]

    return pd.DataFrame(
        [
            _record(name, severity, mask.sum(), risk, recommendation)
            for name, severity, mask, risk, recommendation in checks
        ]
    )
