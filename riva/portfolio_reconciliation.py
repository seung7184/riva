"""Reconcile one synthetic RIVA snapshot and reproduce a funding sensitivity."""
from __future__ import annotations

import argparse
import math
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

from riva.raroc import calculate_raroc
from riva.synthetic_portfolio import PRODUCT_TYPES, generate_synthetic_portfolio

KEYS = ["client_id", "product_type", "source_date"]
INPUTS = [
    "outstanding", "limit", "headroom", "ead", "ead_1y", "pd", "lgd",
    "margin_bps", "fee_income", "credit_fee_bps", "commitment_fee_bps",
    "guarantee_fee_bps", "cross_sell_income", "ftp_bps", "operating_cost_bps",
    "tax_rate", "pricing_capital", "capital_scaling_factor",
]
AMOUNTS = ["exposure_base", "expected_loss", "funding_cost", "operating_cost",
           "total_income", "tax_cost", "risk_adjusted_return", "capital_required"]
SHOCKS = (0, 25, 50, 75, 100)


def validate_snapshot(book: pd.DataFrame) -> None:
    """Strict contract for this opt-in pipeline; existing app rules are unchanged."""
    missing = set(KEYS + INPUTS) - set(book.columns)
    if missing or book.empty or not book.columns.is_unique:
        raise ValueError(f"Empty or invalid snapshot schema; missing: {sorted(missing)}")
    if book[KEYS].isna().any().any() or book.client_id.duplicated().any():
        raise ValueError("Missing keys or duplicate synthetic row identifiers")
    if not book.client_id.map(lambda x: isinstance(x, str) and bool(x.strip())).all():
        raise ValueError("Invalid synthetic row identifier")
    if not book.product_type.isin(PRODUCT_TYPES).all() or book.source_date.nunique() != 1:
        raise ValueError("Unknown product or mixed snapshot dates")
    if not book[INPUTS].apply(pd.api.types.is_numeric_dtype).all():
        raise ValueError("Numeric inputs required")
    if not np.isfinite(book[INPUTS].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite financial inputs")
    if not book[["pd", "lgd", "tax_rate"]].apply(lambda s: s.between(0, 1)).all().all():
        raise ValueError("PD, LGD and tax rate must be within [0, 1]")
    if (book[["outstanding", "limit", "headroom", "ead", "ead_1y"]] < 0).any().any():
        raise ValueError("Negative exposure inputs")
    if (book.outstanding > book["limit"] + 0.01).any() or not np.allclose(
        book.headroom, book["limit"] - book.outstanding, atol=0.011, rtol=0
    ):
        raise ValueError("Inconsistent drawn exposure or headroom")
    if (book[["pricing_capital", "capital_scaling_factor"]] <= 0).any().any():
        raise ValueError("Capital inputs must be positive")


def reconcile_snapshot(book: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return calculated rows and SQL product aggregates, checking row and total ties."""
    validate_snapshot(book)
    rows = calculate_raroc(book)
    if not np.isfinite(rows[AMOUNTS + ["raroc"]].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite calculation outputs")
    if (rows.capital_required <= 0).any() or (rows.exposure_base <= 0).any():
        raise ValueError("Non-positive capital or pricing exposure base")
    columns = KEYS + INPUTS + AMOUNTS + ["raroc"]
    sums = ", ".join(f"SUM({name}) AS {name}" for name in AMOUNTS)
    with closing(sqlite3.connect(":memory:")) as con:
        rows[columns].to_sql("exposures", con, index=False, if_exists="fail")
        con.execute("CREATE UNIQUE INDEX exposure_key ON exposures(client_id)")
        errors = con.execute("""
            SELECT COUNT(*) FROM exposures
            WHERE ABS(expected_loss - pd * lgd * ead_1y) > 0.000001
               OR ABS(exposure_base - CASE WHEN product_type = 'Term Loan'
                   THEN outstanding ELSE ead_1y END) > 0.000001
               OR ABS(funding_cost - exposure_base * ftp_bps / 10000.0) > 0.000001
               OR ABS(risk_adjusted_return - (total_income - funding_cost
                   - operating_cost - expected_loss - tax_cost)) > 0.000001
               OR ABS(raroc - risk_adjusted_return / capital_required) > 0.000000001
        """).fetchone()[0]
        if errors:
            raise ValueError(f"SQL financial reconciliation failed for {errors} rows")
        grouped = pd.read_sql_query(f"""
            SELECT product_type, COUNT(*) AS row_count, {sums},
                   AVG(raroc) AS mean_raroc,
                   SUM(risk_adjusted_return) / SUM(capital_required) AS aggregate_raroc
            FROM exposures GROUP BY product_type ORDER BY product_type
        """, con)
    if grouped.row_count.sum() != len(rows) or not np.allclose(
        grouped[AMOUNTS].sum(), rows[AMOUNTS].sum(), rtol=1e-12, atol=1e-6
    ):
        raise ValueError("Product totals do not reconcile to calculated rows")
    return rows, grouped


def funding_sensitivity(book: pd.DataFrame) -> pd.DataFrame:
    """Reprice only FTP inputs; no change to existing pricing methodology."""
    baseline, _ = reconcile_snapshot(book)
    records = []
    for bps in SHOCKS:
        shocked = book.copy()
        shocked["ftp_bps"] += bps
        rows, grouped = reconcile_snapshot(shocked)
        if not np.allclose(rows.expected_loss, baseline.expected_loss, rtol=0, atol=1e-8):
            raise ValueError("Expected loss changed under an FTP-only shock")
        if not np.allclose(rows.funding_cost - baseline.funding_cost,
                           baseline.exposure_base * bps / 10_000, rtol=1e-10, atol=1e-8):
            raise ValueError("Funding shock does not reconcile")
        if not np.allclose(rows.capital_required, baseline.capital_required, rtol=0, atol=1e-8):
            raise ValueError("Capital changed under an FTP-only shock")
        totals = grouped[AMOUNTS].sum()
        records.append({"ftp_shock_bps": bps, "mean_raroc": rows.raroc.mean(),
                        "aggregate_raroc": totals.risk_adjusted_return / totals.capital_required,
                        "expected_loss": totals.expected_loss, "funding_cost": totals.funding_cost,
                        "risk_adjusted_return": totals.risk_adjusted_return,
                        "capital_required": totals.capital_required})
    return pd.DataFrame(records)


def sensitivity_svg(sensitivity: pd.DataFrame) -> str:
    """Draw the two distinct RAROC measures from the computed sensitivity table."""
    values = sensitivity[["mean_raroc", "aggregate_raroc"]] * 100
    low = min(0, math.floor(float(values.min().min()))) - 1
    high = max(0, math.ceil(float(values.max().max()))) + 1
    x = lambda i: 86 + i * 132
    y = lambda v: 306 - (v - low) / (high - low) * 228
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 400" role="img">',
           '<title>RAROC under an FTP shock, synthetic portfolio</title>',
           '<rect width="700" height="400" fill="#fff"/>',
           '<g font-family="Arial,sans-serif" font-size="13" fill="#172b3a">',
           '<text x="30" y="30" font-size="20" font-weight="bold">Funding cost sensitivity</text>',
           '<text x="30" y="51">RAROC (%) | unchanged synthetic exposures and capital</text>']
    for v in np.linspace(low, high, 5):
        out.append(f'<path d="M76 {y(v):.1f} H636" stroke="#d9e0e5"/><text x="69" y="{y(v)+4:.1f}" text-anchor="end">{v:.1f}%</text>')
    for i, bps in enumerate(sensitivity.ftp_shock_bps):
        out.append(f'<text x="{x(i)}" y="328" text-anchor="middle">+{bps}</text>')
    for col, color, name, lx in [("mean_raroc", "#0f766e", "Mean exposure RAROC", 90),
                                ("aggregate_raroc", "#334155", "Total return / total capital", 350)]:
        points = " ".join(f"{x(i)},{y(v):.1f}" for i, v in enumerate(values[col]))
        out.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3"/>')
        for i, v in enumerate(values[col]):
            out.append(f'<circle cx="{x(i)}" cy="{y(v):.1f}" r="4" fill="{color}"/>')
        out.append(f'<path d="M{lx} 379 h24" stroke="{color}" stroke-width="3"/><text x="{lx+31}" y="383">{name}</text>')
    out.append('<text x="350" y="353" text-anchor="middle">Funding-rate increase (basis points)</text></g></svg>')
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--rows", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    book = generate_synthetic_portfolio(rows=args.rows, seed=args.seed)
    _, products = reconcile_snapshot(book)
    sensitivity = funding_sensitivity(book)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    products.to_csv(args.output_dir / "product_totals.csv", index=False, float_format="%.10g")
    sensitivity.to_csv(args.output_dir / "funding_sensitivity.csv", index=False, float_format="%.10g")
    (args.output_dir / "funding_sensitivity.svg").write_text(sensitivity_svg(sensitivity), encoding="utf-8")
    print(f"Synthetic snapshot: {len(book)} rows, seed={args.seed}, date={book.source_date.iloc[0]}")
    print(sensitivity.to_string(index=False))


if __name__ == "__main__":
    main()
