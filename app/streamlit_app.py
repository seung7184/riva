"""Streamlit app for the synthetic RIVA learning lab."""

from __future__ import annotations

import streamlit as st
import pandas as pd

from riva.dq_checks import run_data_quality_checks
from riva.flowcharts import PRICE_CALIBRATION_DOT, RAROC_FORMULA_DOT
from riva.memo_generator import generate_stakeholder_memo
from riva.pricing_decomposition import calculate_pricing_decomposition
from riva.raroc import calculate_raroc
from riva.raroc_variants import (
    calculate_ex_ante_raroc,
    calculate_ex_post_projected_raroc,
    calculate_realized_raroc,
)
from riva.scenarios import SCENARIOS, compare_scenario, sector_scenario_ranking
from riva.synthetic_portfolio import generate_synthetic_portfolio


DISCLAIMER = (
    "RIVA is a synthetic educational simulator. Formulas are simplified. "
    "It is not investment advice, not lending advice, not a bank production model, "
    "not based on real bank data, not based on employer data, not based on "
    "proprietary assumptions, and outputs are illustrative rather than decisioning tools."
)


st.set_page_config(page_title="RIVA - Synthetic Risk Pricing Lab", layout="wide")

st.title("RIVA — Synthetic Risk Pricing Lab")
st.caption("Risk-adjusted Value Analytics")
st.warning(DISCLAIMER)

with st.sidebar:
    st.header("Synthetic Inputs")
    rows = st.slider("Rows", min_value=50, max_value=2_000, value=500, step=50)
    seed = st.number_input("Seed", min_value=0, value=42, step=1)
    selected_scenario_name = st.selectbox("Scenario", list(SCENARIOS.keys()))

portfolio = generate_synthetic_portfolio(rows=rows, seed=seed)

with st.sidebar:
    product_options = ["All"] + sorted(portfolio["product_type"].unique().tolist())
    sector_options = ["All"] + sorted(portfolio["sector"].unique().tolist())
    selected_product = st.selectbox("Product type", product_options)
    selected_sector = st.selectbox("Sector", sector_options)

filtered = portfolio.copy()
if selected_product != "All":
    filtered = filtered[filtered["product_type"] == selected_product]
if selected_sector != "All":
    filtered = filtered[filtered["sector"] == selected_sector]

base = calculate_raroc(filtered)
row_decomposition, portfolio_summary, product_summary = calculate_pricing_decomposition(filtered)
scenario_function = SCENARIOS[selected_scenario_name]
scenario_portfolio = calculate_raroc(scenario_function(filtered))
scenario_comparison = compare_scenario(filtered, scenario_function)
scenario_ranking = sector_scenario_ranking(filtered, scenario_function)
dq_summary = run_data_quality_checks(filtered)
memo = generate_stakeholder_memo(selected_scenario_name, scenario_comparison, dq_summary)

(
    overview_tab,
    portfolio_tab,
    economics_tab,
    variants_tab,
    pricing_tab,
    scenarios_tab,
    dq_tab,
    memo_tab,
    flowcharts_tab,
    methodology_tab,
) = st.tabs(
    [
        "Overview",
        "Portfolio",
        "Product Economics",
        "RAROC Variants",
        "Pricing Decomposition",
        "Scenarios",
        "Data Quality",
        "Memo",
        "Flowcharts",
        "Methodology Guide",
    ]
)

with overview_tab:
    st.subheader("Portfolio Overview")
    below_target = row_decomposition["raroc"] < row_decomposition["raroc_target"]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Exposure", f"{base['exposure_base'].sum():,.0f}")
    col2.metric("Total Income", f"{base['total_income'].sum():,.0f}")
    col3.metric("Funding Cost", f"{base['funding_cost'].sum():,.0f}")
    col4.metric("Operating Cost", f"{base['operating_cost'].sum():,.0f}")
    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Expected Loss", f"{base['expected_loss'].sum():,.0f}")
    col6.metric("Risk-adjusted Return", f"{base['risk_adjusted_return'].sum():,.0f}")
    col7.metric("Average RAROC", f"{base['raroc'].mean():.2%}")
    col8.metric(
        "Below-target Exposure",
        f"{row_decomposition.loc[below_target, 'exposure_base'].sum():,.0f}",
    )
    st.dataframe(portfolio_summary, use_container_width=True)

with portfolio_tab:
    st.subheader("Synthetic Portfolio")
    st.write(DISCLAIMER)
    st.dataframe(filtered.head(100), use_container_width=True)

with economics_tab:
    st.subheader("Product Economics")
    st.dataframe(
        base[
            [
                "client_id",
                "sector",
                "product_type",
                "outstanding",
                "limit",
                "headroom",
                "ead_1y",
                "spread_income",
                "total_fee_income",
                "cross_sell_income",
                "total_income",
                "funding_cost",
                "operating_cost",
                "expected_loss",
                "risk_adjusted_return",
                "raroc",
            ]
        ].head(100),
        use_container_width=True,
    )

with variants_tab:
    st.subheader("RAROC Variants")
    ex_ante = calculate_ex_ante_raroc(filtered)
    ex_post = calculate_ex_post_projected_raroc(filtered)
    realized = calculate_realized_raroc(filtered)
    variant_summary = (
        pd.concat(
            [
                ex_ante[["raroc_variant", "raroc", "risk_adjusted_return"]],
                ex_post[["raroc_variant", "raroc", "risk_adjusted_return"]],
                realized[["raroc_variant", "raroc", "risk_adjusted_return"]],
            ],
            ignore_index=True,
        )
        .groupby("raroc_variant")
        .agg(
            average_raroc=("raroc", "mean"),
            total_risk_adjusted_return=("risk_adjusted_return", "sum"),
        )
    )
    st.dataframe(variant_summary, use_container_width=True)
    st.write(
        "Ex-ante uses expected synthetic inputs. Ex-post projected refreshes selected "
        "synthetic assumptions. Realized is illustrative and uses generated synthetic "
        "realized fields when actual realized fields are absent."
    )

with pricing_tab:
    st.subheader("Pricing Decomposition")
    st.dataframe(product_summary, use_container_width=True)
    st.dataframe(
        row_decomposition[
            [
                "client_id",
                "sector",
                "product_type",
                "funding_component_bps",
                "operating_component_bps",
                "risk_component_bps",
                "capital_return_component_bps",
                "required_price_bps",
                "fee_equivalent_bps",
                "booked_price_bps",
                "pricing_gap_bps",
            ]
        ].head(100),
        use_container_width=True,
    )

with scenarios_tab:
    st.subheader(selected_scenario_name)
    st.dataframe(scenario_comparison, use_container_width=True)
    col1, col2, col3 = st.columns(3)
    col1.metric("Base Avg RAROC", f"{base['raroc'].mean():.2%}")
    col2.metric("Scenario Avg RAROC", f"{scenario_portfolio['raroc'].mean():.2%}")
    col3.metric(
        "RAR Impact",
        f"{scenario_comparison.loc['risk_adjusted_return', 'delta']:,.0f}",
    )
    st.dataframe(scenario_ranking, use_container_width=True)

with dq_tab:
    st.subheader("Data-quality Summary")
    st.dataframe(dq_summary, use_container_width=True)

with memo_tab:
    st.subheader("Stakeholder Memo")
    st.markdown(memo)

with flowcharts_tab:
    st.subheader("Price Calibration Flow")
    st.write("The flow shows how synthetic records move from objective setting to memo and monitoring.")
    st.graphviz_chart(PRICE_CALIBRATION_DOT)
    st.subheader("RAROC Formula Flow")
    st.write("The formula flow shows how income, cost, risk, tax, and capital feed the simplified price gap.")
    st.graphviz_chart(RAROC_FORMULA_DOT)

with methodology_tab:
    st.subheader("Methodology Guide")
    st.write(
        "RIVA uses a public educational RAROC structure: total income less funding "
        "cost, operating cost, expected loss, and tax divided by capital required. "
        "The pricing decomposition translates those drivers into funding, operating, "
        "risk, and capital-return basis-point components."
    )
    st.write(DISCLAIMER)
