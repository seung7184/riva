# RIVA - Synthetic Risk Pricing Lab

**RIVA** means **Risk-adjusted Value Analytics**.

App title: **RIVA — Synthetic Risk Pricing Lab**

RIVA is a public-safe learning lab for simplified RAROC and price-calibration analytics. It generates a synthetic credit portfolio, calculates product-level economics, compares RAROC variants, decomposes required price, runs scenarios, checks data quality, renders flowcharts, and drafts a generic stakeholder memo.

## Important Disclaimer

RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice. It is not lending advice. It is not a bank production model. It is not based on real bank data. It is not based on employer data. It is not based on proprietary assumptions. Outputs are illustrative and not decisioning tools.

## Why This Upgrade Exists

The project was upgraded from a simple synthetic RAROC demo into a more detailed public-safe price-calibration learning lab. The methodology base is `docs/source_raroc_public_educational_guide.md`, summarized for RIVA in `docs/raroc_methodology_public.md`.

## Methodology Summary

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

```mermaid
flowchart LR
    Objective --> SyntheticPortfolio["Synthetic Portfolio"]
    SyntheticPortfolio --> DataQualityGate["Data Quality Gate"]
    DataQualityGate --> ProductEconomics["Product Economics"]
    ProductEconomics --> RAROCCalculation["RAROC Calculation"]
    RAROCCalculation --> PricingDecomposition["Pricing Decomposition"]
    PricingDecomposition --> ScenarioSimulation["Scenario Simulation"]
    ScenarioSimulation --> BeforeAfter["Before/After Comparison"]
    BeforeAfter --> StakeholderMemo["Stakeholder Memo"]
    StakeholderMemo --> Monitoring["Monitoring / Back-testing"]
```

These diagrams are educational and synthetic. They are not production workflows.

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
