# RIVA

I built RIVA to work through credit pricing on a portfolio I could share. It uses synthetic term loans, revolving credit lines and guarantees. The model calculates what each exposure earns after funding costs, operating costs, expected loss and tax, then divides that return by the capital required. All data and assumptions are illustrative.

## Worked example

I raised the funding rate by 50 basis points on 100 exposures and kept their booked prices fixed.

| Metric | Base case | Higher FTP |
| --- | ---: | ---: |
| Mean exposure-level RAROC | −2.45% | −7.02% |
| Mean booked price less required price | −165.83 bps | −215.83 bps |
| Exposure below the 10% RAROC hurdle, in millions of model currency units | 49.74 | 53.12 |

Another 3.37 million in exposure falls below the 10% hurdle. Expected loss stays the same because the credit assumptions stay the same. The RAROC shown here is a simple average across exposures.

To reproduce the table, install the [requirements](requirements.txt) and run this from the repository root. RAROC is returned as a decimal and exposure in model currency units.

```python
from riva import apply_ftp_funding_cost_shock, compare_scenario, generate_synthetic_portfolio

book = generate_synthetic_portfolio(rows=100, seed=42)
comparison = compare_scenario(book, apply_ftp_funding_cost_shock)
print(comparison.loc[["average_raroc", "average_pricing_gap_bps", "below_hurdle_exposure"]])
```

[Scenario code](riva/scenarios.py) · [Tests](tests/test_scenarios.py) · [Methodology and assumptions](docs/raroc_methodology_public.md)

## How pricing works

A term loan earns a spread on the outstanding balance. A revolving line can also earn a commitment fee on the undrawn amount. For a guarantee, the fee is charged on the limit. The [pricing calculation](riva/pricing_decomposition.py) uses those differences to compare the booked price with the price required to cover costs and earn the target return.

The [data checks](riva/dq_checks.py) flag inputs that can distort the comparison, including a limit below the drawn balance and a missing probability of default. The [methodology notes](docs/raroc_methodology_public.md) cover the assumptions behind each calculation.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
python -m streamlit run app/streamlit_app.py
```
