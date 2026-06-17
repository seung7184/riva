"""Educational data-quality checks for synthetic RIVA portfolios."""

from __future__ import annotations

import pandas as pd


def _false_mask(portfolio: pd.DataFrame) -> pd.Series:
    return pd.Series(False, index=portfolio.index)


def _missing_mask(portfolio: pd.DataFrame, column: str) -> pd.Series:
    if column not in portfolio.columns:
        return pd.Series(True, index=portfolio.index)
    return portfolio[column].isna()


def _missing_any_mask(portfolio: pd.DataFrame, columns: list[str]) -> pd.Series:
    mask = _false_mask(portfolio)
    for column in columns:
        mask = mask | _missing_mask(portfolio, column)
    return mask


def _numeric_out_of_range(
    portfolio: pd.DataFrame,
    column: str,
    lower: float,
    upper: float,
) -> pd.Series:
    if column not in portfolio.columns:
        return _false_mask(portfolio)
    values = pd.to_numeric(portfolio[column], errors="coerce")
    return values.notna() & ((values < lower) | (values > upper))


def _negative_numeric(portfolio: pd.DataFrame, column: str) -> pd.Series:
    if column not in portfolio.columns:
        return _false_mask(portfolio)
    values = pd.to_numeric(portfolio[column], errors="coerce")
    return values.notna() & (values < 0)


def _duplicate_client_mask(portfolio: pd.DataFrame) -> pd.Series:
    if "client_id" not in portfolio.columns:
        return _false_mask(portfolio)
    return portfolio["client_id"].duplicated(keep=False)


def _stale_source_date_mask(
    portfolio: pd.DataFrame,
    as_of_date: str,
    stale_days: int,
) -> pd.Series:
    if "source_date" not in portfolio.columns:
        return _false_mask(portfolio)
    source_dates = pd.to_datetime(portfolio["source_date"], errors="coerce")
    cutoff = pd.Timestamp(as_of_date) - pd.Timedelta(days=stale_days)
    return source_dates.notna() & (source_dates < cutoff)


def _limit_below_outstanding_mask(portfolio: pd.DataFrame) -> pd.Series:
    if not {"limit", "outstanding"}.issubset(portfolio.columns):
        return _false_mask(portfolio)
    return portfolio["limit"] < portfolio["outstanding"]


def _headroom_mismatch_mask(portfolio: pd.DataFrame) -> pd.Series:
    if not {"limit", "outstanding", "headroom"}.issubset(portfolio.columns):
        return _false_mask(portfolio)
    expected = portfolio["limit"] - portfolio["outstanding"]
    return (portfolio["headroom"] - expected).abs() > 1.0


def _capital_required_mask(portfolio: pd.DataFrame) -> pd.Series:
    if "capital_required" in portfolio.columns:
        values = pd.to_numeric(portfolio["capital_required"], errors="coerce")
    elif {"pricing_capital", "capital_scaling_factor"}.issubset(portfolio.columns):
        values = portfolio["pricing_capital"] * portfolio["capital_scaling_factor"]
    else:
        return pd.Series(True, index=portfolio.index)
    return values.isna() | (values <= 0)


def _missing_product_fee_mask(portfolio: pd.DataFrame) -> pd.Series:
    mask = _false_mask(portfolio)
    if "product_type" not in portfolio.columns:
        return pd.Series(True, index=portfolio.index)
    if "commitment_fee_bps" not in portfolio.columns:
        mask = mask | (portfolio["product_type"] == "Revolving Credit Line")
    else:
        mask = mask | (
            (portfolio["product_type"] == "Revolving Credit Line")
            & portfolio["commitment_fee_bps"].isna()
        )
    if "guarantee_fee_bps" not in portfolio.columns:
        mask = mask | (portfolio["product_type"] == "Guarantee")
    else:
        mask = mask | (
            (portfolio["product_type"] == "Guarantee")
            & portfolio["guarantee_fee_bps"].isna()
        )
    return mask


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
    """Run public-safe checks that explain inputs that can distort RAROC."""
    checks = [
        ("Missing PD", "High", _missing_mask(portfolio, "pd"), "Missing PD can understate or block expected loss.", "Confirm synthetic PD completeness before interpreting RAROC."),
        ("Missing LGD", "High", _missing_mask(portfolio, "lgd"), "Missing LGD can distort expected loss.", "Confirm synthetic LGD completeness before scenario analysis."),
        ("Missing EAD / EAD_1Y", "High", _missing_any_mask(portfolio, ["ead", "ead_1y"]), "Missing exposure can omit risk and income from totals.", "Confirm EAD and EAD_1Y completeness for every synthetic record."),
        ("Missing sector", "Medium", _missing_mask(portfolio, "sector"), "Missing sector prevents segment-level scenarios.", "Assign a synthetic sector before comparing scenarios."),
        ("Missing product_type", "Medium", _missing_mask(portfolio, "product_type"), "Missing product type blocks product-specific economics.", "Assign one of the supported synthetic product types."),
        ("PD out of range", "High", _numeric_out_of_range(portfolio, "pd", 0.0, 1.0), "PD outside 0-100% can create misleading expected loss.", "Keep PD values between 0 and 1."),
        ("LGD out of range", "High", _numeric_out_of_range(portfolio, "lgd", 0.0, 1.0), "LGD outside 0-100% can create misleading expected loss.", "Keep LGD values between 0 and 1."),
        ("Negative EAD", "High", _negative_numeric(portfolio, "ead"), "Negative EAD can reverse portfolio risk totals.", "Review exposure signs and use non-negative EAD."),
        ("Negative outstanding", "High", _negative_numeric(portfolio, "outstanding"), "Negative drawn exposure can reverse income and utilization.", "Review exposure signs and use non-negative outstanding."),
        ("Negative limit", "High", _negative_numeric(portfolio, "limit"), "Negative limits can distort headroom and utilization.", "Review committed exposure signs and use non-negative limits."),
        ("Limit below outstanding", "High", _limit_below_outstanding_mask(portfolio), "Outstanding above limit can distort utilization and headroom.", "Reconcile synthetic limit and outstanding fields."),
        ("Headroom mismatch", "Medium", _headroom_mismatch_mask(portfolio), "Headroom mismatch can distort commitment fee income.", "Set headroom equal to limit minus outstanding."),
        ("Utilization out of range", "Medium", _numeric_out_of_range(portfolio, "utilization", 0.0, 1.0), "Utilization outside 0-100% can distort exposure interpretation.", "Recalculate utilization as outstanding divided by limit."),
        ("Negative margin", "Medium", _negative_numeric(portfolio, "margin_bps"), "Negative margin can create misleading income outputs.", "Review synthetic pricing signs."),
        ("Missing FTP", "High", _missing_mask(portfolio, "ftp_bps"), "Missing FTP blocks funding-cost calculation.", "Confirm FTP basis points before pricing decomposition."),
        ("Missing operating cost", "Medium", _missing_mask(portfolio, "operating_cost_bps"), "Missing OpEx blocks operating-cost allocation.", "Confirm operating-cost basis points before comparing RAROC."),
        ("Tax rate out of range", "Medium", _numeric_out_of_range(portfolio, "tax_rate", 0.0, 1.0), "Invalid tax rates can overstate or understate risk-adjusted return.", "Keep tax_rate between 0 and 1."),
        ("Missing pricing capital", "High", _missing_mask(portfolio, "pricing_capital"), "Missing capital prevents RAROC denominator calculation.", "Confirm synthetic pricing capital completeness."),
        ("Missing capital scaling factor", "High", _missing_mask(portfolio, "capital_scaling_factor"), "Missing scaling factor prevents capital-required calculation.", "Confirm synthetic capital scaling factor completeness."),
        ("Zero or negative capital required", "High", _capital_required_mask(portfolio), "Invalid capital required can produce undefined or misleading RAROC.", "Use positive pricing capital and scaling factor."),
        ("Duplicate client_id", "Medium", _duplicate_client_mask(portfolio), "Duplicate synthetic clients can double-count exposure.", "Review duplicate identifiers before aggregating results."),
        ("Stale source_date", "Low", _stale_source_date_mask(portfolio, as_of_date, stale_days), "Older snapshots may not reflect the intended baseline.", "Refresh or label the synthetic snapshot date before presenting."),
        ("Missing product-specific fee", "Medium", _missing_product_fee_mask(portfolio), "Missing commitment or guarantee fees can understate product income.", "Populate commitment_fee_bps for revolving lines and guarantee_fee_bps for guarantees."),
    ]

    return pd.DataFrame(
        [
            _record(name, severity, mask.sum(), risk, recommendation)
            for name, severity, mask, risk, recommendation in checks
        ]
    )
