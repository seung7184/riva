# RAROC Formula Flow

## Public-safety note

RIVA is a synthetic educational simulator. Formulas are simplified. It is not investment advice, not lending advice, not a bank production model, not based on real bank data, not based on employer data, not based on proprietary assumptions, and outputs are illustrative rather than decisioning tools.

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

## Explanation

The formula flow shows how product revenue becomes total income, then funding cost, operating cost, expected loss, and tax reduce return. Capital required converts risk-adjusted return into RAROC, and the target return feeds the simplified required price and pricing gap.

## Limitations

The formula is intentionally simplified for public education. It does not include institution-specific tax treatment, capital model design, policy overlays, approval governance, market constraints, or production decisioning.
