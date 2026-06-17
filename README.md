# RIVA - Synthetic Risk Pricing Lab

**RIVA** means **Risk-adjusted Value Analytics**.

App title: **RIVA — Synthetic Risk Pricing Lab**

RIVA is a small public-safe learning lab for simplified risk-adjusted pricing analytics. It generates a synthetic credit portfolio, calculates simplified RAROC fields, compares a small set of scenario shocks, runs basic data-quality checks, and drafts a generic stakeholder memo.

## Important Disclaimer

This project is a synthetic educational simulator.

The formulas and distributions are intentionally simplified for learning and public demonstration.

It is not investment advice.

It is not a bank production model.

It is not based on employer data, real bank data, internal model names, employer-specific process names, confidential information, or proprietary assumptions.

## Completed Scope

### Phase 0: Public-Safe Retrospective

- Generic retrospective in `docs/phase_0_retrospective.md`
- Clear statement of what must never be included publicly
- One-sentence project goal

### Phase 1: Thin-Slice MVP

- Synthetic portfolio generator
- Simplified RAROC engine
- Agriculture +25 bps margin scenario
- Minimal Streamlit app foundation
- README and pytest coverage

### Phase 2: Practical Pain Modules

- Data-quality framework in `riva/dq_checks.py`
- Scenario simulator extension in `riva/scenarios.py`
- Scenario comparison helper with before, after, and delta metrics
- Stakeholder memo generator in `riva/memo_generator.py`
- Streamlit tabs for Overview, RAROC, Scenarios, Data Quality, and Memo
- Tests for DQ checks, scenario behavior, deterministic synthetic generation, and memo sections

### Phase 3: Career Packaging / Public Demo Documentation

Chosen because it has the highest learning and interview value with the least complexity.

- `docs/career_packaging.md`
- `docs/demo_walkthrough.md`
- `prompts/codex_agent_prompt.md`
- `prompts/code_review_prompt.md`

Backlog Phase 3 options:

- Databricks-style / PySpark-inspired pipeline structure
- AI Context Tutor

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

## Scenarios

RIVA includes exactly three simple scenarios:

- Agriculture +25 bps margin
- SME PD +10 percent relative shock
- CRE LGD +15 percent relative shock

These scenarios are mechanical and educational. They do not model customer behavior, approval decisions, governance, calibration, or real-world pricing actions.

## Data-Quality Checks

The data-quality module reports:

- Missing PD
- Missing LGD
- Missing EAD
- Missing sector
- LGD out of range
- PD out of range
- Negative EAD
- Missing margin_bps
- Duplicate client_id
- Stale source_date

Each result includes a check name, severity, failed row count, business risk, and recommendation.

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

## Run Tests

```bash
python -m pytest -v
```

## Import Check

```bash
python - <<'PY'
from riva import (
    SCENARIOS,
    calculate_raroc,
    compare_scenario,
    generate_stakeholder_memo,
    generate_synthetic_portfolio,
    run_data_quality_checks,
)

portfolio = generate_synthetic_portfolio(rows=10, seed=123)
result = calculate_raroc(portfolio)
comparison = compare_scenario(portfolio, SCENARIOS["Agriculture +25 bps margin"])
dq_summary = run_data_quality_checks(portfolio)
memo = generate_stakeholder_memo(
    "Agriculture +25 bps margin",
    comparison,
    dq_summary,
)

print("import_check=ok")
print(f"portfolio_shape={portfolio.shape}")
print(f"result_columns={list(result.columns)}")
print(f"raroc_nulls={result['raroc'].isna().sum()}")
print(f"memo_chars={len(memo)}")
PY
```

## Project Structure

```text
riva-risk-lab/
├── README.md
├── requirements.txt
├── app/
│   └── streamlit_app.py
├── docs/
│   ├── ai_usage_policy.md
│   ├── career_packaging.md
│   ├── demo_walkthrough.md
│   ├── phase_0_retrospective.md
│   └── project_charter.md
├── prompts/
│   ├── codex_agent_prompt.md
│   └── code_review_prompt.md
├── riva/
│   ├── __init__.py
│   ├── dq_checks.py
│   ├── memo_generator.py
│   ├── raroc.py
│   ├── scenarios.py
│   └── synthetic_portfolio.py
└── tests/
    ├── test_dq_checks.py
    ├── test_memo_generator.py
    ├── test_raroc.py
    └── test_scenarios.py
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
- `data_quality_flag`: label that records the row as a synthetic educational record.
