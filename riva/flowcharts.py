"""Reusable flowchart definitions for RIVA docs and Streamlit."""

PRICE_CALIBRATION_DOT = """
digraph price_calibration_flow {
    graph [rankdir=LR, bgcolor="transparent", pad="0.2", nodesep="0.35", ranksep="0.55"];
    node [shape=box, style="rounded,filled", color="#CBD5E1", penwidth=1.4, fontname="Arial", fontsize=18, margin="0.18,0.12"];
    edge [color="#64748B", arrowsize=0.75, penwidth=1.4];

    portfolio [label="Objective\\n+ Synthetic Portfolio", fillcolor="#E0F2FE", color="#0369A1"];
    guardrails [label="Public-safe Guardrails\\nSynthetic only\\nSimplified formulas\\nNot production", fillcolor="#ECFDF5", color="#0F766E"];
    dq [label="Data Quality Gate\\nInput caveats", fillcolor="#FFFBEB", color="#B45309"];
    analytics [label="Product Economics\\n+ RAROC Calculation\\n+ Pricing Decomposition", fillcolor="#F8FAFC"];
    scenario [label="Scenario Simulation\\n+ Before / After", fillcolor="#F8FAFC"];
    memo [label="Stakeholder Memo\\n+ Monitoring Discussion", fillcolor="#F8FAFC"];

    portfolio -> guardrails -> dq -> analytics -> scenario -> memo;
}
"""

RAROC_FORMULA_DOT = """
digraph raroc_formula_flow {
    graph [rankdir=LR, bgcolor="transparent", pad="0.2", nodesep="0.35", ranksep="0.55"];
    node [shape=box, style="rounded,filled", color="#CBD5E1", penwidth=1.4, fontname="Arial", fontsize=18, margin="0.18,0.12"];
    edge [color="#64748B", arrowsize=0.75, penwidth=1.4];

    income [label="Revenue Components\\n+ Total Income", fillcolor="#ECFDF5", color="#0F766E"];
    costs [label="Funding Cost\\n+ Operating Cost\\n+ Expected Loss", fillcolor="#FFFBEB", color="#B45309"];
    return [label="Tax Cost\\n+ Risk-adjusted Return", fillcolor="#E0F2FE", color="#0369A1"];
    capital [label="Capital Required\\n+ RAROC", fillcolor="#F8FAFC"];
    pricing [label="Required Price\\n+ Pricing Gap", fillcolor="#F8FAFC"];

    income -> costs -> return -> capital -> pricing;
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
