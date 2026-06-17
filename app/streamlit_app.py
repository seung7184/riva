"""Minimal Streamlit page for the synthetic RIVA learning lab."""

import streamlit as st

from riva.dq_checks import run_data_quality_checks
from riva.memo_generator import generate_stakeholder_memo
from riva.raroc import calculate_raroc
from riva.scenarios import SCENARIOS, compare_scenario
from riva.synthetic_portfolio import generate_synthetic_portfolio


st.set_page_config(page_title="RIVA - Synthetic Risk Pricing Lab", layout="wide")

st.title("RIVA — Synthetic Risk Pricing Lab")
st.caption("Risk-adjusted Value Analytics")

st.warning(
    "Synthetic educational simulator only. Not investment advice. "
    "Not a bank production model. Formulas are simplified. "
    "Not based on employer data, real bank data, confidential information, "
    "or proprietary assumptions."
)

with st.sidebar:
    st.header("Synthetic Inputs")
    rows = st.slider("Portfolio rows", min_value=50, max_value=2_000, value=500, step=50)
    seed = st.number_input("Random seed", min_value=0, value=42, step=1)
    selected_scenario_name = st.selectbox("Scenario", list(SCENARIOS.keys()))

portfolio = generate_synthetic_portfolio(rows=rows, seed=seed)
base = calculate_raroc(portfolio)
scenario_function = SCENARIOS[selected_scenario_name]
scenario_portfolio = calculate_raroc(scenario_function(portfolio))
scenario_comparison = compare_scenario(portfolio, scenario_function)
dq_summary = run_data_quality_checks(portfolio)
memo = generate_stakeholder_memo(
    scenario_name=selected_scenario_name,
    comparison=scenario_comparison,
    dq_summary=dq_summary,
)

base_income = base["risk_adjusted_income"].sum()
scenario_income = scenario_portfolio["risk_adjusted_income"].sum()

overview_tab, raroc_tab, scenarios_tab, dq_tab, memo_tab = st.tabs(
    ["Overview", "RAROC", "Scenarios", "Data Quality", "Memo"]
)

with overview_tab:
    st.subheader("Synthetic Portfolio Sample")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total EAD", f"{base['ead'].sum():,.0f}")
    col2.metric("Total Expected Loss", f"{base['expected_loss'].sum():,.0f}")
    col3.metric("Total Gross Income", f"{base['gross_income'].sum():,.0f}")
    col4.metric("Average RAROC", f"{base['raroc'].mean():.2%}")
    st.dataframe(base.head(25), use_container_width=True)

with raroc_tab:
    st.subheader("Simplified RAROC Metrics")
    below_hurdle = base.loc[base["raroc"] < 0.10, "ead"].sum()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total EAD", f"{base['ead'].sum():,.0f}")
    col2.metric("Total Expected Loss", f"{base['expected_loss'].sum():,.0f}")
    col3.metric("Total Gross Income", f"{base['gross_income'].sum():,.0f}")
    col4.metric("Below-Hurdle Exposure", f"{below_hurdle:,.0f}")
    st.write(
        "Simplified RAROC = (gross income + fee income - expected loss) "
        "/ capital allocated."
    )
    st.dataframe(
        base[
            [
                "client_id",
                "sector",
                "ead",
                "pd",
                "lgd",
                "margin_bps",
                "expected_loss",
                "gross_income",
                "risk_adjusted_income",
                "raroc",
            ]
        ].head(50),
        use_container_width=True,
    )

with scenarios_tab:
    st.subheader(selected_scenario_name)
    st.write(
        "The Agriculture scenario adds 25 bps margin to Agriculture rows. "
        "The SME scenario applies a 10% relative PD shock to SME rows. "
        "The CRE scenario applies a 15% relative LGD shock to CRE rows."
    )
    col1, col2, col3 = st.columns(3)
    col1.metric("Base Avg RAROC", f"{base['raroc'].mean():.2%}")
    col2.metric("Scenario Avg RAROC", f"{scenario_portfolio['raroc'].mean():.2%}")
    col3.metric("Scenario Income Impact", f"{scenario_income - base_income:,.0f}")
    st.dataframe(scenario_comparison, use_container_width=True)

    sector_comparison = (
        base.groupby("sector", as_index=False)
        .agg(
            ead=("ead", "sum"),
            base_raroc=("raroc", "mean"),
            base_risk_adjusted_income=("risk_adjusted_income", "sum"),
        )
        .merge(
            scenario_portfolio.groupby("sector", as_index=False).agg(
                scenario_raroc=("raroc", "mean"),
                scenario_risk_adjusted_income=("risk_adjusted_income", "sum"),
            ),
            on="sector",
        )
    )
    sector_comparison["income_impact"] = (
        sector_comparison["scenario_risk_adjusted_income"]
        - sector_comparison["base_risk_adjusted_income"]
    )
    st.dataframe(sector_comparison, use_container_width=True)

with dq_tab:
    st.subheader("Data Quality Checks")
    st.dataframe(dq_summary, use_container_width=True)

with memo_tab:
    st.subheader("Stakeholder Memo")
    st.markdown(memo)
