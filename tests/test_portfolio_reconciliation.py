import numpy as np
import pandas as pd
import pytest

from riva.portfolio_reconciliation import funding_sensitivity, reconcile_snapshot, sensitivity_svg
from riva.synthetic_portfolio import generate_synthetic_portfolio


def test_product_totals_and_capital_weighted_return():
    book = generate_synthetic_portfolio(rows=100, seed=42)
    rows, grouped = reconcile_snapshot(book)
    assert grouped.row_count.sum() == 100
    assert set(grouped.product_type) == set(book.product_type)
    assert grouped.expected_loss.sum() == pytest.approx((book.pd * book.lgd * book.ead_1y).sum())
    assert grouped.capital_required.sum() == pytest.approx(rows.capital_required.sum())
    assert grouped.risk_adjusted_return.sum() / grouped.capital_required.sum() == pytest.approx(-0.0467, abs=0.0001)
    assert rows.raroc.mean() != pytest.approx(rows.risk_adjusted_return.sum() / rows.capital_required.sum())


def test_funding_sensitivity_reconciles_and_does_not_mutate_input():
    book = generate_synthetic_portfolio(rows=100, seed=42)
    original = book.copy(deep=True)
    result = funding_sensitivity(book)
    assert result.ftp_shock_bps.tolist() == [0, 25, 50, 75, 100]
    assert result.aggregate_raroc.is_monotonic_decreasing
    assert result.mean_raroc.is_monotonic_decreasing
    assert np.allclose(result.expected_loss, result.expected_loss.iloc[0])
    assert np.allclose(result.capital_required, result.capital_required.iloc[0])
    assert result.loc[2, "aggregate_raroc"] == pytest.approx(-0.09, abs=0.0001)
    pd.testing.assert_frame_equal(book, original)
    svg = sensitivity_svg(result)
    assert "Total return / total capital" in svg and "<polyline" in svg


@pytest.mark.parametrize("column,value,reason", [
    ("pd", 1.1, "within"), ("lgd", -0.1, "within"), ("tax_rate", np.nan, "Non-finite"),
    ("pricing_capital", 0, "positive"), ("headroom", -1, "Negative"),
    ("headroom", 123456789, "Inconsistent"), ("product_type", "Unknown", "Unknown"),
    ("source_date", "2026-02-28", "mixed snapshot"),
])
def test_invalid_inputs_are_rejected_by_opt_in_pipeline(column, value, reason):
    book = generate_synthetic_portfolio(rows=10, seed=42)
    book.loc[0, column] = value
    with pytest.raises(ValueError, match=reason):
        reconcile_snapshot(book)


def test_duplicate_keys_and_missing_columns_fail():
    book = generate_synthetic_portfolio(rows=10, seed=42)
    with pytest.raises(ValueError, match="duplicate"):
        reconcile_snapshot(pd.concat([book, book.iloc[[0]]]))
    with pytest.raises(ValueError, match="missing"):
        reconcile_snapshot(book.drop(columns="pd"))
