# Reconciled portfolio snapshot and funding sensitivity

This example takes a synthetic loan-level snapshot through an explicit input contract, the existing RAROC calculation and an independent SQL reconciliation of selected financial identities. It adds a reporting path without changing the existing Streamlit app or calculation methodology.

## Data and checks

The default snapshot contains 100 generated rows, seed 42, dated 2026-01-31. The client identifier is a unique **synthetic row key**, not a general assumption about client-to-exposure cardinality. Amounts are in model currency units; PD, LGD, tax rates and RAROC are fractions, and FTP is in basis points.

The opt-in pipeline rejects missing fields, duplicate identifiers, mixed snapshot dates, non-finite financial inputs, out-of-range PD/LGD/tax rates, negative exposures, inconsistent headroom and non-positive capital or pricing exposure bases. It checks one snapshot-date value, not the calendar validity of that value. These checks do not replace the advisory data-quality checks in the app.

The calculated rows are loaded into an in-memory SQLite table with a unique index. SQL checks expected loss, product-specific pricing exposure, funding costs, net return and RAROC against the inputs and intermediate amounts. Product sums and counts reconcile against the calculated rows. The SQL checks are not an independent full implementation of revenue, tax and capital methodology. This is a small local example, not a distributed or incremental data pipeline.

## Funding sensitivity

![Funding sensitivity of mean exposure RAROC and total return divided by total capital](analysis/funding_sensitivity.svg)

| FTP increase | Mean exposure RAROC | Total return / total capital |
| ---: | ---: | ---: |
| 0 bps | -2.45% | -4.67% |
| 25 bps | -4.71% | -6.82% |
| 50 bps | -7.02% | -9.00% |
| 75 bps | -9.36% | -11.21% |
| 100 bps | -11.75% | -13.44% |

Only FTP changes. Expected loss remains about 933,641, and capital remains about 5,998,981 model currency units. At +50 bps, funding cost increases by about 278,588. The change in after-tax return is smaller in absolute terms because the illustrative tax charge decreases when positive pre-tax profits fall. A weighted portfolio result and an arithmetic mean of exposure-level ratios answer different questions.

The source results are [product totals](analysis/product_totals.csv) and [funding sensitivity](analysis/funding_sensitivity.csv). They are synthetic, not observations of borrowers or evidence of predictive model performance.

## Reproduce

From the repository root, after installing requirements:

```bash
python -m riva.portfolio_reconciliation --rows 100 --seed 42 --output-dir output
python -m pytest -q tests/test_portfolio_reconciliation.py
```

The command generates both CSVs and the SVG directly from the existing calculation engine. The checked-in example was generated using Python 3.13.5, NumPy 2.3.5 and pandas 2.2.3. CSV rates are stored as fractions. Small numerical differences may occur across library versions.

See the [financial methodology](raroc_methodology_public.md) and [technical case study](technical_case_study.md) for the model assumptions, including the distinction between the pricing gap and an after-tax target-return solver.
