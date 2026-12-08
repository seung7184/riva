"""Reusable flowchart definitions for RIVA docs and Streamlit."""

PRICE_CALIBRATION_DOT = """
digraph price_calibration_flow {
    graph [rankdir=LR, bgcolor="transparent", pad="0.2", nodesep="0.35", ranksep="0.55"];
    node [shape=box, style="rounded,filled", color="#CBD5E1", penwidth=1.4, fontname="Arial", fontsize=18, margin="0.18,0.12"];
    edge [color="#64748B", arrowsize=0.75, penwidth=1.4];

    portfolio [label="Filtered Synthetic Portfolio", fillcolor="#E0F2FE", color="#0369A1"];
    dq [label="Advisory Data Quality Checks", fillcolor="#FFFBEB", color="#B45309"];
    analytics [label="Product Economics\\n+ RAROC Calculation\\n+ Pricing Decomposition", fillcolor="#F8FAFC"];
    scenario [label="Scenario Simulation\\n+ Before / After", fillcolor="#F8FAFC"];
    outputs [label="Tables and Charts", fillcolor="#F8FAFC"];
    memo [label="Stakeholder Memo", fillcolor="#F8FAFC"];

    portfolio -> analytics;
    portfolio -> scenario;
    portfolio -> dq;
    analytics -> outputs;
    scenario -> outputs;
    dq -> outputs;
    scenario -> memo;
    dq -> memo;
}
"""

RAROC_FORMULA_DOT = """
digraph raroc_formula_flow {
    graph [rankdir=LR, bgcolor="transparent", pad="0.2", nodesep="0.35", ranksep="0.55"];
    node [shape=box, style="rounded,filled", color="#CBD5E1", penwidth=1.4, fontname="Arial", fontsize=18, margin="0.18,0.12"];
    edge [color="#64748B", arrowsize=0.75, penwidth=1.4];

    income [label="Total Income", fillcolor="#ECFDF5", color="#0F766E"];
    costs [label="Funding Cost\\n+ Operating Cost\\n+ Expected Loss", fillcolor="#FFFBEB", color="#B45309"];
    net_return [label="Pre-tax Return\\nLess Tax", fillcolor="#E0F2FE", color="#0369A1"];
    capital [label="Capital Required", fillcolor="#F8FAFC"];
    raroc [label="RAROC\\nReturn / Capital", fillcolor="#F8FAFC"];
    target [label="Target Return Rate", fillcolor="#F8FAFC"];
    base [label="Pricing Exposure Base", fillcolor="#F8FAFC"];
    required [label="Simplified Required Price", fillcolor="#F8FAFC"];
    booked [label="Booked Margin + Fee Equivalent", fillcolor="#F8FAFC"];
    gap [label="Pricing Gap\\nBooked - Required", fillcolor="#F8FAFC"];

    income -> net_return;
    costs -> net_return;
    net_return -> raroc;
    capital -> raroc;
    costs -> required;
    capital -> required;
    target -> required;
    base -> required;
    base -> booked;
    booked -> gap;
    required -> gap;
}
"""

PRICE_CALIBRATION_MERMAID = """
flowchart TD
    P["Filtered synthetic portfolio"] --> A["Product economics, RAROC and pricing decomposition"]
    P --> D["Advisory data quality checks"]
    P --> S["Scenario simulation and before/after comparison"]
    A --> O["Tables and charts"]
    D --> O
    S --> O
    D --> M["Stakeholder memo"]
    S --> M
"""

RAROC_FORMULA_MERMAID = """
flowchart TD
    I["Total income"] --> R["Pre-tax return less tax"]
    C["Funding, operating costs and expected loss"] --> R
    R --> E["RAROC = return / capital"]
    K["Capital required"] --> E
    C --> P["Simplified required price"]
    K --> P
    T["Target return rate"] --> P
    X["Pricing exposure base"] --> P
    X --> B["Booked margin plus fee equivalent"]
    B --> G["Pricing gap = booked - required"]
    P --> G
"""
