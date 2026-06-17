# RIVA - Synthetic Risk Pricing Lab

**RIVA** means **Risk-adjusted Value Analytics**.

App title: **RIVA — Synthetic Risk Pricing Lab**

RIVA is a small learning MVP for exploring simplified risk-adjusted pricing context with synthetic data. It generates a fake credit portfolio, calculates simplified RAROC fields, applies one sector pricing scenario, and shows the result in a minimal Streamlit app.

## Important Disclaimer

This project is a synthetic educational simulator.

It is not investment advice.

It is not a bank production model.

It is not based on employer data, real bank data, internal model names, employer-specific process names, confidential information, or proprietary assumptions.

The formulas and distributions are intentionally simplified for learning and public-safe demonstration.

## Phase 1 Scope

- Synthetic portfolio generator
- Simple RAROC engine
- One scenario: Agriculture +25 bps margin
- Minimal Streamlit page
- One pytest test for the RAROC engine

No FastAPI, Supabase, Next.js, MLflow, database, authentication, deployment setup, or Phase 2/Phase 3 features are included.

## Simplified Formulas

Expected Loss:

```text
Expected Loss = PD x LGD x EAD
```

Gross Income:

```text
Gross Income = EAD x margin_bps / 10000
```

Risk-adjusted Income:

```text
Risk-adjusted Income = Gross Income + Fee Income - Expected Loss
```

RAROC:

```text
RAROC = Risk-adjusted Income / Capital Allocated
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the Streamlit App

```bash
streamlit run app/streamlit_app.py
```

## Run Tests

```bash
pytest
```

## Project Structure

```text
riva-risk-lab/
├── README.md
├── requirements.txt
├── app/
│   └── streamlit_app.py
├── riva/
│   ├── __init__.py
│   ├── synthetic_portfolio.py
│   ├── raroc.py
│   └── scenarios.py
└── tests/
    └── test_raroc.py
```

## Field Meanings

- `client_id`: synthetic client identifier, never a real customer.
- `sector`: synthetic sector used for segmentation and scenario analysis.
- `product_type`: synthetic lending product category.
- `ead`: exposure at default, the synthetic amount at risk if default occurs.
- `pd`: probability of default, expressed as a decimal.
- `lgd`: loss given default, expressed as a decimal.
- `margin_bps`: annual lending margin in basis points.
- `fee_income`: synthetic non-margin income.
- `capital_allocated`: simplified synthetic capital assigned to the exposure.
- `risk_band`: simple readable grouping derived from synthetic PD.
- `source_date`: synthetic data snapshot date.
- `data_quality_flag`: Phase 1 placeholder label for synthetic educational records.
