# RIVA · Synthetic credit pricing lab

How much does a loan need to earn to cover funding, operating costs, expected credit losses and the return required on capital? RIVA explores that question across term loans, revolving credit lines and guarantees. The Python calculations can be inspected directly or explored in Streamlit.

## Worked example

Raise the funds transfer price (FTP) by 50 basis points across 100 synthetic exposures while holding booked prices and credit assumptions fixed.

| Metric | Base case | Higher FTP |
| --- | ---: | ---: |
| Mean exposure-level RAROC | −2.45% | −7.02% |
| Mean booked price less required price | −165.83 bps | −215.83 bps |
| Exposure below the 10% RAROC hurdle, in millions of model currency units | 49.74 | 53.12 |

The average pricing shortfall widens by 50 bps. Expected loss stays constant because the shock changes the cost of funding. The mean RAROC gives each row equal weight. A portfolio return calculated from total earnings and total capital can differ.

After installing the [requirements](requirements.txt), run from the repository root:

```python
from riva import apply_ftp_funding_cost_shock, compare_scenario, generate_synthetic_portfolio

book = generate_synthetic_portfolio(rows=100, seed=42)
comparison = compare_scenario(book, apply_ftp_funding_cost_shock)
print(comparison.loc[["average_raroc", "average_pricing_gap_bps", "below_hurdle_exposure"]])
```

[Scenario code](riva/scenarios.py) · [Tests](tests/test_scenarios.py) · [Methodology and assumptions](docs/raroc_methodology_public.md)

## Methodology

RIVA uses this simplified RAROC structure:

```text
RAROC = Risk-Adjusted Return / Capital Required
Risk-Adjusted Return = Total Income - Funding Cost - Operating Cost - Expected Loss - Tax Cost
Capital Required = Pricing Capital x Capital Scaling Factor
```

Product economics include spread income, explicit fees, credit fees, commitment fees, guarantee fees, cross-sell income, FTP funding cost, operating cost, expected loss, tax, and capital required.

## Product Economics

- Term loans earn spread income on outstanding exposure.
- Revolving credit lines earn spread income on outstanding and commitment fee income on headroom.
- Guarantees are primarily fee-based through guarantee fee income on limit.
- Funding and operating cost use a product-specific exposure base.

## RAROC Variants

- Ex-ante RAROC uses expected synthetic pricing inputs.
- Ex-post projected RAROC applies updated synthetic assumptions.
- Realized RAROC uses synthetic realized fields if present, otherwise illustrative generated realized fields.

## Pricing Decomposition

RIVA decomposes required price into funding, operating, risk, and capital-return components:

```text
Required Price bps = Funding Component + Operating Component + Risk Component + Capital Return Component
Pricing Gap bps = Booked Price bps - Required Price bps
```

## Scenarios

RIVA includes exactly five public-safe scenarios:

- Agriculture +25 bps margin
- SME PD +10% relative shock
- CRE LGD +15% relative shock
- FTP +50 bps funding-cost shock
- Low-RAROC pricing uplift

Scenario comparison includes income impact, funding cost impact, operating cost impact, expected loss impact, risk-adjusted return impact, average RAROC change, below-target exposure, and sector ranking.

## Data-Quality Checks

The data-quality module reports missing PD, LGD, EAD/EAD_1Y, sector, product type, FTP, operating cost, pricing capital, capital scaling factor, product-specific fees, out-of-range PD/LGD/tax/utilization, negative exposure fields, limit below outstanding, headroom mismatch, duplicate client IDs, stale source date, and invalid capital required.

Each result includes `check_name`, `severity`, `failed_rows`, `business_risk`, and `recommendation`.

## Price Calibration Flowcharts

Flowcharts are visible in the Streamlit app, README, and docs.

- [Price Calibration Flow](docs/flowcharts/price_calibration_flow.md)
- [RAROC Formula Flow](docs/flowcharts/raroc_formula_flow.md)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the Streamlit App

```bash
python -m streamlit run app/streamlit_app.py
```

The app includes tabs for Overview, Portfolio, Product Economics, RAROC Variants, Pricing Decomposition, Scenarios, Data Quality, Memo, Flowcharts, and Methodology Guide.

## Run Tests

```bash
python -m pytest -v
```

## Import Check

```bash
python - <<'PY'
from riva import generate_synthetic_portfolio, calculate_raroc

portfolio = generate_synthetic_portfolio(rows=10, seed=123)
result = calculate_raroc(portfolio)

print("import_check=ok")
print(f"portfolio_shape={portfolio.shape}")
print(f"columns={list(result.columns)}")
print(f"raroc_nulls={result['raroc'].isna().sum()}")
PY
```

## Key Files

- `riva/synthetic_portfolio.py`: deterministic synthetic portfolio generator.
- `riva/raroc.py`: product economics and RAROC calculations.
- `riva/raroc_variants.py`: ex-ante, ex-post projected, and realized illustrative variants.
- `riva/pricing_decomposition.py`: required price and pricing gap decomposition.
- `riva/scenarios.py`: five public-safe scenarios.
- `riva/dq_checks.py`: data-quality checks.
- `riva/memo_generator.py`: public-safe memo generator.
- `riva/flowcharts.py`: reusable Graphviz and Mermaid flowchart definitions.
- `app/streamlit_app.py`: interactive Streamlit lab.

## Limitations

RIVA uses simplified formulas, synthetic distributions, mechanical scenarios, and educational assumptions. It does not model customer behavior, real calibration, model validation, policy governance, approval decisions, production monitoring, investment advice, lending advice, or real portfolio steering.
