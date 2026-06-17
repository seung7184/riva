"""Minimal Streamlit page for RIVA Phase 1."""

import streamlit as st

from riva.raroc import calculate_raroc
from riva.scenarios import apply_agriculture_margin_scenario
from riva.synthetic_portfolio import generate_synthetic_portfolio


st.set_page_config(page_title="RIVA - Synthetic Risk Pricing Lab", layout="wide")

st.title("RIVA — Synthetic Risk Pricing Lab")
st.caption("Risk-adjusted Value Analytics")

st.warning(
    "Synthetic educational simulator only. Not investment advice. "
    "Not a bank production model. Not based on employer data or proprietary assumptions."
)

with st.sidebar:
    st.header("Synthetic Inputs")
    rows = st.slider("Portfolio rows", min_value=50, max_value=2_000, value=500, step=50)
    seed = st.number_input("Random seed", min_value=0, value=42, step=1)

portfolio = generate_synthetic_portfolio(rows=rows, seed=seed)
base = calculate_raroc(portfolio)
scenario = calculate_raroc(apply_agriculture_margin_scenario(portfolio))

base_income = base["risk_adjusted_income"].sum()
scenario_income = scenario["risk_adjusted_income"].sum()

col1, col2, col3 = st.columns(3)
col1.metric("Total EAD", f"{base['ead'].sum():,.0f}")
col2.metric("Base Avg RAROC", f"{base['raroc'].mean():.2%}")
col3.metric(
    "Scenario Income Impact",
    f"{scenario_income - base_income:,.0f}",
    help="Agriculture rows receive +25 bps margin in the Phase 1 scenario.",
)

st.subheader("Scenario")
st.write("Agriculture +25 bps margin")

comparison = (
    base.groupby("sector", as_index=False)
    .agg(
        ead=("ead", "sum"),
        base_raroc=("raroc", "mean"),
        base_risk_adjusted_income=("risk_adjusted_income", "sum"),
    )
    .merge(
        scenario.groupby("sector", as_index=False).agg(
            scenario_raroc=("raroc", "mean"),
            scenario_risk_adjusted_income=("risk_adjusted_income", "sum"),
        ),
        on="sector",
    )
)
comparison["income_impact"] = (
    comparison["scenario_risk_adjusted_income"]
    - comparison["base_risk_adjusted_income"]
)

st.dataframe(comparison, use_container_width=True)

st.subheader("Synthetic Portfolio Sample")
st.dataframe(base.head(25), use_container_width=True)
