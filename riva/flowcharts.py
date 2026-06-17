"""Reusable flowchart definitions for RIVA docs and Streamlit."""

PRICE_CALIBRATION_DOT = """
digraph price_calibration_flow {
    graph [rankdir=LR, bgcolor="transparent"];
    node [shape=box, style="rounded,filled", fillcolor="#F8FAFC", color="#334155", fontname="Arial"];
    edge [color="#64748B"];
    objective [label="Objective"];
    portfolio [label="Synthetic Portfolio"];
    dq [label="Data Quality Gate"];
    economics [label="Product Economics"];
    raroc [label="RAROC Calculation"];
    decomposition [label="Pricing Decomposition"];
    scenario [label="Scenario Simulation"];
    comparison [label="Before/After Comparison"];
    memo [label="Stakeholder Memo"];
    monitoring [label="Monitoring / Back-testing"];
    objective -> portfolio -> dq -> economics -> raroc -> decomposition -> scenario -> comparison -> memo -> monitoring;
}
"""

RAROC_FORMULA_DOT = """
digraph raroc_formula_flow {
    graph [rankdir=LR, bgcolor="transparent"];
    node [shape=box, style="rounded,filled", fillcolor="#F8FAFC", color="#334155", fontname="Arial"];
    edge [color="#64748B"];
    revenue [label="Revenue Components"];
    income [label="Total Income"];
    funding [label="Funding Cost"];
    operating [label="Operating Cost"];
    el [label="Expected Loss"];
    tax [label="Tax"];
    rar [label="Risk-Adjusted Return"];
    capital [label="Capital Required"];
    raroc [label="RAROC"];
    required [label="Required Price"];
    gap [label="Pricing Gap"];
    revenue -> income -> funding -> operating -> el -> tax -> rar -> capital -> raroc -> required -> gap;
}
"""

PRICE_CALIBRATION_MERMAID = """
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
"""

RAROC_FORMULA_MERMAID = """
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
"""
