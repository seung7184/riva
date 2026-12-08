# Technical case study: credit pricing sensitivities

## Question

How do changes in funding, credit risk and pricing affect a synthetic credit portfolio? The comparison is useful when the same portfolio needs to be examined under different assumptions without conflating changes in product mix with changes in risk parameters.

The project uses invented exposures. It is not a lending recommendation or a production pricing system.

## Data and implementation

The [portfolio generator](../riva/synthetic_portfolio.py) draws term loans, revolving credit lines and guarantees from simple distributions using a seeded NumPy random generator. Each row contains sector, product, drawn and committed balances, current and one-year EAD, PD, LGD, revenue rates, costs and a capital proxy. No parameter is estimated from observed borrower outcomes.

The calculations are Pandas transformations separate from Streamlit. The [workflow diagram](flowcharts/price_calibration_flow.md) shows the actual calculation and reporting paths. The [app](../app/streamlit_app.py) filters synthetic exposures, invokes the calculation modules and displays the outputs. The data-quality report is advisory rather than an enforced ingestion gate.

## A worked exposure

The term-loan fixture in [test_raroc.py](../tests/test_raroc.py) uses outstanding and one-year EAD of 1,000,000, PD of 2%, LGD of 40%, margin of 150 bps, funding rate of 50 bps, operating rate of 20 bps, explicit fee of 2,000, credit fee of 10 bps, cross-sell income of 500, tax of 25% and pricing capital of 80,000 scaled by 1.25.

| Calculation | Amount |
| --- | ---: |
| Spread income | 15,000 |
| Explicit fee + credit fee + cross-sell income | 3,500 |
| Total income | 18,500 |
| Funding cost | −5,000 |
| Operating cost | −2,000 |
| Expected loss (0.02 × 0.40 × 1,000,000) | −8,000 |
| Pre-tax return | 3,500 |
| Tax (25% of positive pre-tax return) | −875 |
| Risk-adjusted return | 2,625 |
| Capital required | 100,000 |
| RAROC | 2.625% |

A 50 bps increase in the funding rate raises funding cost by 5,000 for this exposure. Pre-tax return becomes −1,500; the model applies no tax credit, so RAROC becomes −1.5%. Expected loss remains 8,000. This is a hand-calculated illustration; the original baseline components are asserted in the linked test.

## Why the price gap is not an inverse RAROC calculation

The [pricing test](../tests/test_pricing_decomposition.py) uses the same exposure economics, with booked margin of 160 bps and target RAROC of 12%. The implemented required price is 50 + 20 + 80 + 120 = 270 bps. Booked price is 160 + 30 = 190 bps, giving a gap of −80 bps.

The gap cannot be interpreted as the exact amount to add to spread to reach 12% after-tax RAROC:

- The capital-return component is not grossed up for tax.
- Booked margin is separate from the margin used in spread income.
- Spread, fee and cost exposure bases differ by product; cross-sell is excluded from booked price.

An inverse price calculation would need to specify which revenue component can change, its exposure base and tax treatment, then reconcile the resulting income against the target return. The current implementation does not provide that solver.

## Portfolio scenarios

I generated 100 exposures with seed 42 and evaluated each implemented scenario against the same baseline. All amounts use model currency units.

| Scenario | Mean RAROC | Total return / total capital | Mean price gap (bps) | EL change | Exposure below 10% hurdle (millions) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | −2.45% | −4.67% | −165.83 | 0 | 49.74 |
| Agriculture margin +25 bps | −2.14% | −4.43% | −165.83 | 0 | 49.74 |
| SME PD +10% relative | −2.73% | −4.94% | −169.31 | 17,535 | 49.74 |
| CRE LGD +15% relative | −2.78% | −4.96% | −169.80 | 18,271 | 49.74 |
| Funding cost +50 bps | −7.02% | −9.00% | −215.83 | 0 | 53.12 |
| Low-RAROC margin uplift | −0.62% | −2.57% | −135.03 | 0 | 48.88 |

The funding shock raises required price by 50 bps without changing expected loss or capital. For every row, the added funding cost reconciles to 0.005 times its pricing exposure base. The aggregate pre-tax return decreases by the same added cost.

The Agriculture scenario changes the income margin but not the separate booked-margin field; average RAROC improves while the price gap is unchanged. The low-RAROC uplift changes both margins by 35 bps for rows below their own target, without solving for the target or guaranteeing that it is reached. A guarantee earns no spread income in the model. These are important distinctions when interpreting the scenario results.

The table reports simple averages and a separate ratio of total return to total capital. Expected loss changes are rounded to whole currency units; other results are rounded as shown.

## Reproduce the results

From the repository root, install [requirements](../requirements.txt) and run:

```python
from riva import SCENARIOS, compare_scenario, generate_synthetic_portfolio

book = generate_synthetic_portfolio(rows=100, seed=42)

for name, scenario in SCENARIOS.items():
    result = compare_scenario(book, scenario)
    after = result["after"]
    print(
        name,
        round(100 * after["average_raroc"], 2),
        round(100 * after["risk_adjusted_return"] / after["capital_required"], 2),
        round(after["average_pricing_gap_bps"], 2),
        round(result.loc["total_expected_loss", "delta"]),
        round(after["below_hurdle_exposure"] / 1e6, 2),
    )
```

The results were reproduced with Python 3.13.5, NumPy 2.3.5 and pandas 2.2.3. The scenario functions and synthetic generator are linked in the [README](../README.md). Verify the financial fixtures with:

```bash
python -m pytest -q tests
```

The tests check expected-loss arithmetic, product-specific income and cost bases, pricing components, deterministic generation, selected scenarios and data-quality checks. They do not establish empirical model performance. The fixed-seed analysis was additionally checked against the per-row funding-cost reconciliation described above.

## Trade-offs and limits

A single-process, vectorized implementation is easy to inspect and reproduce, but does not establish performance at bank-scale volumes. Synthetic data permits public examination of the methodology, but cannot establish predictive accuracy or statistical calibration. Missing input treatment and advisory data-quality checks are not a complete production control framework. The scenarios are sensitivity tests, not forecasts or observed financial impacts.
