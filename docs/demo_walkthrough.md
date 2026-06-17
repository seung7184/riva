# Demo Walkthrough

## Public-safety note

RIVA is a synthetic educational simulator. It uses simplified formulas, is not investment advice, is not a bank production model, and is not based on employer data, confidential information, or proprietary assumptions.

## How to run the app

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/streamlit_app.py
```

## What the user sees

The app opens as "RIVA — Synthetic Risk Pricing Lab" with a clear disclaimer, sidebar controls for portfolio size, seed, and scenario selection, and five tabs: Overview, RAROC, Scenarios, Data Quality, and Memo.

## Overview tab

The Overview tab shows portfolio-level totals and a sample of synthetic records.

## RAROC tab

The RAROC tab shows simplified portfolio metrics and selected calculated fields. RAROC is calculated as risk-adjusted income divided by capital allocated.

## Scenarios tab

The Scenarios tab compares the baseline portfolio with one selected scenario. The three available scenarios are Agriculture +25 bps margin, SME PD +10 percent relative shock, and CRE LGD +15 percent relative shock.

## Scenario interpretation

The Agriculture scenario changes margin income for Agriculture rows only. The SME scenario increases PD for SME rows only. The CRE scenario increases LGD for CRE rows only. Each scenario is mechanical and educational.

## RAROC interpretation

Higher simplified RAROC means the synthetic record or portfolio produces more risk-adjusted income per unit of allocated synthetic capital. It does not represent a real approval, pricing, or investment recommendation.

## Data-quality checks

The Data Quality tab reports basic input checks such as missing PD, missing LGD, missing EAD, missing sector, out-of-range PD or LGD, negative EAD, missing margin, duplicate client identifiers, and stale source dates.

## Memo generation

The Memo tab creates a generic markdown memo from the selected scenario comparison and the data-quality summary. It is intended as a communication exercise, not a decision memo for real activity.

## Limitations

RIVA uses simplified formulas, synthetic distributions, fixed scenarios, and basic pandas checks. It does not model customer behavior, governance, stress testing, validation, calibration, or production controls.
