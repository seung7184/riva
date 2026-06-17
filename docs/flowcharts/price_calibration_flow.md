# Price Calibration Flow

## Public-safety note

RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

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

## Explanation

The flow starts with a learning objective, generates a synthetic portfolio, checks data quality, calculates product economics and RAROC, decomposes required price, simulates a scenario, compares before and after outputs, drafts a stakeholder memo, and frames monitoring or back-testing questions.

## Limitations

This flow is a simplified educational workflow. It is not a production approval process, not a model validation workflow, and not based on confidential or real bank data.
