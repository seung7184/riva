# Demo Walkthrough

## Public-safety note

RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

## Run the app

```bash
python -m streamlit run app/streamlit_app.py
```

## What the user sees

The app opens as "RIVA — Synthetic Risk Pricing Lab" with a public-safety disclaimer, controls for rows, seed, scenario, product type, and sector, and ten tabs.

## Overview

The overview shows exposure, income, funding cost, operating cost, expected loss, risk-adjusted return, average RAROC, and below-target exposure.

## Portfolio

The portfolio tab shows the filtered synthetic records and the generated fields used by downstream calculations.

## Product Economics

This tab shows product-specific spread income, fee income, funding cost, operating cost, expected loss, risk-adjusted return, and RAROC.

## RAROC Variants

This tab compares ex-ante, ex-post projected, and realized illustrative RAROC views.

## Pricing Decomposition

This tab shows required price, booked price, fee-equivalent basis points, and pricing gap by row and product type.

## Scenarios

The scenarios tab compares before/after metrics for the selected public-safe scenario and includes a sector ranking.

## Data Quality

The data-quality tab reports missing, inconsistent, out-of-range, stale, duplicated, or product-incomplete inputs that could distort simplified RAROC outputs.

## Memo

The memo tab creates a generic public-safe stakeholder memo from scenario and data-quality outputs.

## Flowcharts

The Flowcharts tab renders the price-calibration flow and RAROC formula flow using local Graphviz definitions.

## Methodology Guide

The methodology tab summarizes the public educational RAROC structure and limitations.

## Limitations

RIVA uses synthetic data, simplified formulas, and mechanical scenarios. It does not model real customer behavior, policy governance, calibration, validation, approval decisions, production monitoring, investment advice, lending advice, or real portfolio steering.
