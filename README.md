# RIVA

RIVA is an independent credit portfolio analytics project using synthetic term loans, revolving credit lines and guarantees. I built it to examine how product economics, funding costs and credit risk affect risk-adjusted returns and pricing.

The calculations are implemented in Python with Pandas and NumPy, separately from the Streamlit interface. All exposures and assumptions are illustrative.

## Financial analytics

[Methodology and assumptions](docs/raroc_methodology_public.md) · [Technical case study](docs/technical_case_study.md)

### Worked example

What happens to a credit portfolio if funding costs rise by 50 basis points while booked prices stay fixed?

With 100 synthetic exposures and seed 42, the model produces:

| Metric | Base case | Higher FTP |
| --- | ---: | ---: |
| Mean exposure-level RAROC | −2.45% | −7.02% |
| Total risk-adjusted return / total capital | −4.67% | −9.00% |
| Mean booked price less required price | −165.83 bps | −215.83 bps |
| Exposure below the 10% RAROC hurdle (millions) | 49.74 | 53.12 |

Amounts are in model currency units. Expected loss is unchanged because PD, LGD and exposure assumptions are unchanged. The arithmetic mean of exposure-level RAROC is different from the ratio of total risk-adjusted return to total capital.

Run the example from the repository root after installing the requirements:

```python
from riva import apply_ftp_funding_cost_shock, compare_scenario, generate_synthetic_portfolio

book = generate_synthetic_portfolio(rows=100, seed=42)
comparison = compare_scenario(book, apply_ftp_funding_cost_shock)
print(comparison.loc[["average_raroc", "average_pricing_gap_bps", "below_hurdle_exposure"]])
print(comparison.loc["risk_adjusted_return"] / comparison.loc["capital_required"])
```

The [technical case study](docs/technical_case_study.md) compares all five implemented scenarios and explains the reconciliation behind this example.

## Data engineering and reconciliation

The [SQL reconciliation and funding sensitivity example](docs/portfolio_reconciliation.md) validates a synthetic snapshot contract, checks selected row-level financial identities, ties product totals to the portfolio and generates reproducible CSV and SVG reports across five FTP increases.

## Statistical modelling research

A separate [credit risk modelling experiment](research/credit_risk_modeling/README.md) uses logistic regression, chronological validation with an explicit label-maturity convention, probability recalibration and feature/score stability analysis. [Executed results](research/credit_risk_modeling/outputs/metrics.json) and [ROC and calibration chart](research/credit_risk_modeling/outputs/validation.svg) are available. This standalone educational experiment is not integrated into the Streamlit app or used as a pricing input.

## How it works

- [Synthetic portfolio](riva/synthetic_portfolio.py): generates exposure, product, sector, PD, LGD, fee, cost and capital inputs from a fixed seed.
- [RAROC](riva/raroc.py): calculates income, funding and operating costs, expected loss, illustrative tax and capital.
- [Pricing decomposition](riva/pricing_decomposition.py): compares booked price with a simplified required-price measure.
- [Scenarios](riva/scenarios.py): changes selected inputs and compares the resulting portfolio metrics.
- [Data quality](riva/dq_checks.py): flags incomplete or inconsistent inputs for review without blocking the calculation.

[Methodology and assumptions](docs/raroc_methodology_public.md) · [Workflow diagram](docs/flowcharts/price_calibration_flow.md) · [Return and pricing diagram](docs/flowcharts/raroc_formula_flow.md)

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q tests
python -m streamlit run app/streamlit_app.py
```

The [tests](tests) cover hand-calculated financial components, product-specific income, pricing decomposition, scenario changes, data-quality rules and reporting. The scenario example was reproduced with Python 3.13.5, NumPy 2.3.5 and pandas 2.2.3. Dependencies are not fully pinned; a fixed seed does not guarantee identical results across all future library versions.

## Scope and limitations

The required price is a simplified comparison, not an exact inverse solution for after-tax RAROC. The data-quality checks are advisory, the capital input is a proxy, and the realized return view is illustrative rather than an empirical back-test. The pricing engine takes supplied PD and LGD inputs; the standalone PD experiment uses invented defaults and provides no empirical or regulatory validation. Neither component optimizes a real portfolio or implements production pricing and approval controls.
