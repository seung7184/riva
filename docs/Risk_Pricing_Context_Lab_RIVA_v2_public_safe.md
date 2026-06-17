# Risk Pricing Context Lab - RIVA v2 Public-Safe Strategy

## Public-safety note

RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

## Executive summary

RIVA upgrades the original Risk Pricing Context Lab idea into a compact public-safe RAROC and price-calibration learning lab. The project uses synthetic data only and turns risk-pricing concepts into a runnable Streamlit app, testable Python modules, flowcharts, documentation, and a generic stakeholder memo.

## Guiding principles

- Do less, but finish properly.
- Public-safe first.
- Synthetic-only data and assumptions.
- Career asset, not a direct revenue bet.
- Clear limitations instead of production claims.

## Methodology upgrade

The methodology is upgraded using the public RAROC educational guide. RIVA now explains income, funding cost, operating cost, expected loss, tax, capital required, RAROC variants, pricing decomposition, monitoring, and back-testing in a simplified implementation.

## Module design

- Synthetic portfolio generator: creates term loan, revolving credit line, and guarantee records.
- Product economics engine: calculates spread, fee income, FTP cost, OpEx, expected loss, tax, and risk-adjusted return.
- RAROC engine: calculates capital required and RAROC using simplified public formulas.
- Pricing decomposition: converts cost, risk, and target capital return into required price and pricing gap.
- RAROC variants: compares ex-ante, ex-post projected, and realized illustrative views.
- Data-quality monitor: flags inputs that can distort simplified RAROC.
- Scenario simulator: runs five public-safe scenarios and before/after comparisons.
- Memo generator: creates a generic stakeholder memo with caveats and limitations.
- Methodology guide: summarizes the public RAROC base for RIVA.
- Flowcharts: explain price calibration and formula flow inside the app and docs.

## Project flowcharts

### Price calibration flow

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

### RAROC formula flow

```mermaid
flowchart LR
    RevenueComponents["Revenue Components"] --> TotalIncome["Total Income"]
    TotalIncome --> FundingCost["Funding Cost"]
    FundingCost --> OperatingCost["Operating Cost"]
    OperatingCost --> ExpectedLoss["Expected Loss"]
    ExpectedLoss --> Tax
    Tax --> RiskAdjustedReturn["Risk-Adjusted Return"]
    RiskAdjustedReturn --> CapitalRequired["Capital Required"]
    CapitalRequired --> RAROC
    RAROC --> RequiredPrice["Required Price"]
    RequiredPrice --> PricingGap["Pricing Gap"]
```

## Phase plan

- Phase 0: public-safe retrospective.
- Phase 1: thin-slice MVP.
- Phase 2: practical pain modules.
- Phase 3: career packaging.
- Phase 4: methodology upgrade based on public RAROC guide.
- Phase 5 optional: Databricks-style pipeline or AI Context Tutor.

## CV and interview language

Built a synthetic, public-safe RAROC and price-calibration learning lab in Python and Streamlit, covering product economics, funding and operating cost, expected loss, capital required, pricing decomposition, scenario analysis, data-quality checks, flowchart-based explanation, and auto-generated stakeholder memos on non-proprietary data.

Interview framing: RIVA is a way to demonstrate risk-pricing context, structured analytical communication, and AI-assisted development without using confidential data or implying production model ownership.

## What is intentionally not included

- Real bank data, real customer data, or actual portfolio records.
- Employer data, employer names, internal model names, employer-specific process names, or confidential terminology.
- Proprietary assumptions, calibration choices, governance processes, screenshots, or internal tooling.
- Production-grade model validation, approval logic, lending decisions, investment advice, or customer-level recommendations.
- SaaS packaging, authentication, database infrastructure, or enterprise deployment.

## Limitations

RIVA is a learning lab. Its formulas are simplified, scenarios are mechanical, distributions are synthetic, and outputs are illustrative. It is useful for public explanation and personal learning, not for real pricing, lending, investment, or decisioning.
