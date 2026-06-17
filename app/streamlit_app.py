"""Streamlit app for the synthetic RIVA learning lab."""

from __future__ import annotations

import math

import pandas as pd
import streamlit as st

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
from riva.scenarios import (
    SCENARIOS,
    compare_scenario,
    sector_scenario_ranking,
)
from riva.synthetic_portfolio import generate_synthetic_portfolio


DISCLAIMER = (
    "Synthetic educational simulator. Simplified formulas. Not investment advice, "
    "not lending advice, not a bank production model, not based on real bank data, "
    "not based on employer data, not based on proprietary assumptions. Outputs are "
    "illustrative, not decisioning tools."
)

SCENARIO_NOTES = {
    "Agriculture +25 bps margin": (
        "Adds 25 bps to synthetic Agriculture margins to show how a targeted price "
        "move flows through income, RAROC, and pricing gap."
    ),
    "SME PD +10% relative shock": (
        "Raises synthetic SME PD assumptions by 10% to show sensitivity to credit "
        "risk deterioration."
    ),
    "CRE LGD +15% relative shock": (
        "Raises synthetic CRE LGD assumptions by 15% to show loss-severity pressure."
    ),
    "FTP +50 bps funding-cost shock": (
        "Adds 50 bps to FTP across the synthetic portfolio to show funding-cost drag."
    ),
    "Low-RAROC pricing uplift": (
        "Adds a simple margin uplift to below-target synthetic rows to illustrate "
        "portfolio steering mechanics."
    ),
}


st.set_page_config(page_title="RIVA - Synthetic Risk Pricing Lab", layout="wide")


def inject_design_system() -> None:
    """Apply a small, app-local visual system on top of Streamlit."""
    st.markdown(
        """
        <style>
        :root {
            --riva-bg: #F8FAFC;
            --riva-card: #FFFFFF;
            --riva-navy: #0F172A;
            --riva-slate: #334155;
            --riva-muted: #64748B;
            --riva-teal: #0F766E;
            --riva-green: #15803D;
            --riva-amber: #B45309;
            --riva-red: #B91C1C;
            --riva-border: #E2E8F0;
        }
        .stApp {
            background: var(--riva-bg);
            color: var(--riva-navy);
        }
        [data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid var(--riva-border);
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: var(--riva-navy);
        }
        .block-container {
            padding-top: 1.2rem;
            max-width: 1380px;
        }
        h1, h2, h3 {
            letter-spacing: 0;
            color: var(--riva-navy);
        }
        h1 {
            font-size: 2.15rem;
            line-height: 1.15;
        }
        h2 {
            font-size: 1.35rem;
            margin-top: 1.1rem;
        }
        h3 {
            font-size: 1rem;
        }
        div[data-testid="stTabs"] button {
            color: var(--riva-slate);
            font-weight: 650;
        }
        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--riva-teal);
            border-bottom-color: var(--riva-teal);
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--riva-border);
            border-radius: 8px;
            overflow: hidden;
        }
        .riva-hero {
            background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%);
            border: 1px solid var(--riva-border);
            border-radius: 8px;
            box-shadow: 0 14px 30px rgba(15, 23, 42, 0.06);
            padding: 1.35rem 1.45rem;
            margin-bottom: 1rem;
        }
        .riva-kicker {
            color: var(--riva-teal);
            font-size: 0.78rem;
            font-weight: 750;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }
        .riva-title {
            color: var(--riva-navy);
            font-size: 2.3rem;
            font-weight: 760;
            line-height: 1.12;
            margin: 0;
        }
        .riva-subtitle {
            color: var(--riva-slate);
            font-size: 1.02rem;
            max-width: 820px;
            margin-top: 0.45rem;
        }
        .riva-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 1rem;
        }
        .riva-badge {
            border: 1px solid #CBD5E1;
            border-radius: 999px;
            color: var(--riva-slate);
            background: #FFFFFF;
            font-size: 0.78rem;
            font-weight: 680;
            padding: 0.25rem 0.55rem;
        }
        .riva-safety {
            background: #F8FAFC;
            border: 1px solid var(--riva-border);
            border-left: 4px solid var(--riva-teal);
            border-radius: 8px;
            color: var(--riva-slate);
            font-size: 0.82rem;
            line-height: 1.45;
            padding: 0.7rem 0.85rem;
            margin: 0.35rem 0 1rem;
        }
        .riva-section-note {
            color: var(--riva-muted);
            font-size: 0.9rem;
            line-height: 1.45;
            margin: -0.2rem 0 0.8rem;
        }
        .riva-card {
            background: var(--riva-card);
            border: 1px solid var(--riva-border);
            border-radius: 8px;
            box-shadow: 0 10px 22px rgba(15, 23, 42, 0.05);
            padding: 0.95rem 1rem;
            margin-bottom: 0.8rem;
        }
        .riva-card-title {
            color: var(--riva-muted);
            font-size: 0.78rem;
            font-weight: 730;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }
        .riva-card-value {
            color: var(--riva-navy);
            font-size: 1.55rem;
            font-weight: 760;
            line-height: 1.15;
        }
        .riva-card-caption {
            color: var(--riva-muted);
            font-size: 0.8rem;
            line-height: 1.35;
            margin-top: 0.25rem;
        }
        .riva-card.positive .riva-card-value { color: var(--riva-green); }
        .riva-card.warning .riva-card-value { color: var(--riva-amber); }
        .riva-card.negative .riva-card-value { color: var(--riva-red); }
        .riva-panel {
            background: #FFFFFF;
            border: 1px solid var(--riva-border);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.95rem;
        }
        .riva-panel strong {
            color: var(--riva-navy);
        }
        .riva-caption {
            color: var(--riva-muted);
            font-size: 0.82rem;
            margin-top: 0.35rem;
        }
        .riva-empty {
            background: #FFFFFF;
            border: 1px dashed #CBD5E1;
            border-radius: 8px;
            color: var(--riva-muted);
            padding: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def fmt_compact(value: float, prefix: str = "") -> str:
    if value is None or pd.isna(value):
        return "n/a"
    sign = "-" if value < 0 else ""
    value = abs(float(value))
    if value >= 1_000_000_000:
        return f"{sign}{prefix}{value / 1_000_000_000:.1f}B"
    if value >= 1_000_000:
        return f"{sign}{prefix}{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{sign}{prefix}{value / 1_000:.1f}K"
    return f"{sign}{prefix}{value:,.0f}"


def fmt_pct(value: float, decimals: int = 1) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{float(value):.{decimals}%}"


def fmt_bps(value: float, decimals: int = 1) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{float(value):+,.{decimals}f} bps"


def fmt_delta(value: float, prefix: str = "") -> str:
    if value is None or pd.isna(value):
        return "n/a"
    sign = "+" if value > 0 else ""
    return f"{sign}{fmt_compact(value, prefix=prefix)}"


def card(label: str, value: str, caption: str = "", tone: str = "") -> None:
    tone_class = f" {tone}" if tone else ""
    st.markdown(
        f"""
        <div class="riva-card{tone_class}">
            <div class="riva-card-title">{label}</div>
            <div class="riva-card-value">{value}</div>
            <div class="riva-card-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel(markdown: str) -> None:
    st.markdown(f'<div class="riva-panel">{markdown}</div>', unsafe_allow_html=True)


def purpose(text: str) -> None:
    st.markdown(f'<p class="riva-section-note">{text}</p>', unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_portfolio(rows: int, seed: int) -> pd.DataFrame:
    return generate_synthetic_portfolio(rows=rows, seed=seed)


def two_column_bar(label: str, data: pd.DataFrame, caption: str) -> None:
    st.subheader(label)
    st.bar_chart(data)
    st.markdown(f'<div class="riva-caption">{caption}</div>', unsafe_allow_html=True)


def scenario_metric(comparison: pd.DataFrame, metric: str, column: str) -> float:
    if metric not in comparison.index:
        return math.nan
    return float(comparison.loc[metric, column])


def scenario_tone(value: float, lower_is_good: bool = False) -> str:
    if pd.isna(value) or value == 0:
        return ""
    positive = value > 0
    if lower_is_good:
        positive = not positive
    return "positive" if positive else "negative"


inject_design_system()

with st.sidebar:
    st.markdown("### Portfolio Controls")
    rows = st.slider("Rows", min_value=50, max_value=2_000, value=500, step=50)
    seed = st.number_input("Seed", min_value=0, value=42, step=1)
    selected_scenario_name = st.selectbox("Scenario", list(SCENARIOS.keys()))

portfolio = load_portfolio(rows=rows, seed=seed)

with st.sidebar:
    product_options = ["All"] + sorted(portfolio["product_type"].unique().tolist())
    sector_options = ["All"] + sorted(portfolio["sector"].unique().tolist())
    selected_product = st.selectbox("Product type", product_options)
    selected_sector = st.selectbox("Sector", sector_options)
    st.markdown(
        f"""
        <div class="riva-safety">
            <strong>Safety note:</strong> {DISCLAIMER}
        </div>
        """,
        unsafe_allow_html=True,
    )

filtered = portfolio.copy()
if selected_product != "All":
    filtered = filtered[filtered["product_type"] == selected_product]
if selected_sector != "All":
    filtered = filtered[filtered["sector"] == selected_sector]

st.markdown(
    """
    <div class="riva-hero">
        <div class="riva-kicker">Risk-adjusted Value Analytics</div>
        <h1 class="riva-title">RIVA - Synthetic Risk Pricing Lab</h1>
        <div class="riva-subtitle">
            A public-safe portfolio steering demo for simplified RAROC, scenario impact,
            pricing decomposition, and data-quality caveats.
        </div>
        <div class="riva-badges">
            <span class="riva-badge">Synthetic</span>
            <span class="riva-badge">Educational</span>
            <span class="riva-badge">Public-safe</span>
            <span class="riva-badge">Not production</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f"""
    <div class="riva-safety">
        <strong>Boundary:</strong> {DISCLAIMER}
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.markdown(
        '<div class="riva-empty">No synthetic records match the selected filters. '
        "Adjust product type or sector to continue the analysis.</div>",
        unsafe_allow_html=True,
    )
    st.stop()

base = calculate_raroc(filtered)
row_decomposition, portfolio_summary, product_summary = calculate_pricing_decomposition(filtered)
scenario_function = SCENARIOS[selected_scenario_name]
scenario_input = scenario_function(filtered)
scenario_portfolio = calculate_raroc(scenario_input)
scenario_row_decomposition, _, scenario_product_summary = calculate_pricing_decomposition(
    scenario_input
)
scenario_comparison = compare_scenario(filtered, scenario_function)
scenario_ranking = sector_scenario_ranking(filtered, scenario_function)
dq_summary = run_data_quality_checks(filtered)
memo = generate_stakeholder_memo(selected_scenario_name, scenario_comparison, dq_summary)

below_target = row_decomposition["raroc"] < row_decomposition["raroc_target"]
target = row_decomposition["raroc_target"].mean()
avg_raroc = row_decomposition["raroc"].mean()
below_target_exposure = row_decomposition.loc[below_target, "exposure_base"].sum()
pricing_gap = row_decomposition["pricing_gap_bps"].mean()
raroc_tone = "positive" if avg_raroc >= target else "warning"
gap_tone = "positive" if pricing_gap >= 0 else "negative"

(
    overview_tab,
    portfolio_tab,
    economics_tab,
    variants_tab,
    pricing_tab,
    scenarios_tab,
    dq_tab,
    flowcharts_tab,
    memo_tab,
    methodology_tab,
) = st.tabs(
    [
        "Executive Overview",
        "Portfolio",
        "Product Economics",
        "RAROC Variants",
        "Pricing Decomposition",
        "Scenarios",
        "Data Quality",
        "Flowcharts",
        "Memo",
        "Methodology",
    ]
)

with overview_tab:
    purpose(
        "Executive snapshot of the selected synthetic portfolio, target status, scenario impact, "
        "and where to inspect the drivers."
    )
    st.subheader("Current portfolio snapshot")
    cols = st.columns(4)
    with cols[0]:
        card("Total exposure", fmt_compact(base["exposure_base"].sum(), "$"), "Product-specific exposure base")
    with cols[1]:
        card("Total income", fmt_compact(base["total_income"].sum(), "$"), "Spread, fees, and cross-sell")
    with cols[2]:
        card("Expected loss", fmt_compact(base["expected_loss"].sum(), "$"), "PD x LGD x EAD")
    with cols[3]:
        card(
            "Risk-adjusted return",
            fmt_compact(base["risk_adjusted_return"].sum(), "$"),
            "Income after cost, loss, and tax",
            scenario_tone(base["risk_adjusted_return"].sum()),
        )
    cols = st.columns(3)
    with cols[0]:
        card("Average RAROC", fmt_pct(avg_raroc), f"Target average {fmt_pct(target)}", raroc_tone)
    with cols[1]:
        card("Below-target exposure", fmt_compact(below_target_exposure, "$"), "RAROC below row-level target", "warning" if below_target_exposure else "positive")
    with cols[2]:
        card("Pricing gap", fmt_bps(pricing_gap), "Booked price minus required price", gap_tone)

    st.subheader("Selected scenario")
    panel(
        f"""
        <strong>{selected_scenario_name}</strong><br>
        {SCENARIO_NOTES[selected_scenario_name]}<br><br>
        <strong>Executive readout:</strong> Base average RAROC is {fmt_pct(scenario_metric(scenario_comparison, "average_raroc", "before"))};
        the scenario moves it to {fmt_pct(scenario_metric(scenario_comparison, "average_raroc", "after"))}.
        Interpret the movement alongside data-quality caveats before using it as a learning example.
        """
    )

    st.subheader("Scenario impact")
    impact_cols = st.columns(5)
    impact_specs = [
        ("Avg RAROC", "average_raroc", "delta", fmt_pct(scenario_metric(scenario_comparison, "average_raroc", "delta")), False),
        ("Income impact", "total_income", "delta", fmt_delta(scenario_metric(scenario_comparison, "total_income", "delta"), "$"), False),
        ("Funding cost", "funding_cost", "delta", fmt_delta(scenario_metric(scenario_comparison, "funding_cost", "delta"), "$"), True),
        ("Expected loss", "expected_loss", "delta", fmt_delta(scenario_metric(scenario_comparison, "expected_loss", "delta"), "$"), True),
        ("Pricing gap", "average_pricing_gap_bps", "delta", fmt_bps(scenario_metric(scenario_comparison, "average_pricing_gap_bps", "delta")), False),
    ]
    for column, (label, metric, _, value, lower_is_good) in zip(impact_cols, impact_specs):
        delta = scenario_metric(scenario_comparison, metric, "delta")
        with column:
            card(label, value, "Scenario delta", scenario_tone(delta, lower_is_good=lower_is_good))

    sector_chart = (
        scenario_ranking.set_index("sector")[["base_raroc", "scenario_raroc"]]
        .rename(columns={"base_raroc": "Base RAROC", "scenario_raroc": "Scenario RAROC"})
        .sort_index()
    )
    two_column_bar(
        "Sector-level RAROC comparison",
        sector_chart,
        "Bars compare average RAROC by synthetic sector before and after the selected scenario.",
    )

with portfolio_tab:
    purpose(
        "Portfolio composition and field definitions for the current synthetic filter set. "
        "Detailed rows stay behind expanders so the first read stays focused."
    )
    col1, col2 = st.columns(2)
    with col1:
        product_mix = base.groupby("product_type")["exposure_base"].sum().sort_values(ascending=False)
        two_column_bar("Exposure by product type", product_mix, "Exposure base by synthetic product type.")
    with col2:
        sector_mix = base.groupby("sector")["exposure_base"].sum().sort_values(ascending=False)
        two_column_bar("Exposure by sector", sector_mix, "Exposure base by synthetic sector.")

    glossary = pd.DataFrame(
        [
            ("outstanding", "Drawn synthetic exposure."),
            ("limit", "Committed synthetic exposure."),
            ("headroom", "Undrawn capacity: limit minus outstanding."),
            ("ead_1y", "One-year expected exposure proxy."),
            ("pricing_capital", "Capital input used for simplified RAROC."),
            ("raroc_target", "Synthetic row-level hurdle used for below-target flags."),
        ],
        columns=["Field", "Meaning"],
    )
    st.subheader("Field glossary")
    st.dataframe(glossary, width="stretch", hide_index=True)
    with st.expander("Sample synthetic rows"):
        st.dataframe(filtered.head(100), width="stretch")

with economics_tab:
    purpose(
        "Product economics bridge from income to risk-adjusted return, with term loan, revolver, "
        "and guarantee treatment kept explicit."
    )
    economics_summary = (
        base.groupby("product_type")
        .agg(
            exposure=("exposure_base", "sum"),
            total_income=("total_income", "sum"),
            funding_cost=("funding_cost", "sum"),
            operating_cost=("operating_cost", "sum"),
            expected_loss=("expected_loss", "sum"),
            tax_cost=("tax_cost", "sum"),
            capital_required=("capital_required", "sum"),
            average_raroc=("raroc", "mean"),
        )
        .sort_values("exposure", ascending=False)
    )
    st.dataframe(
        economics_summary.style.format(
            {
                "exposure": "{:,.0f}",
                "total_income": "{:,.0f}",
                "funding_cost": "{:,.0f}",
                "operating_cost": "{:,.0f}",
                "expected_loss": "{:,.0f}",
                "tax_cost": "{:,.0f}",
                "capital_required": "{:,.0f}",
                "average_raroc": "{:.2%}",
            }
        ),
        width="stretch",
    )
    panel(
        """
        <strong>Product treatment:</strong> Term loans earn spread income on drawn exposure.
        Revolving credit lines combine drawn spread income with commitment fees on headroom.
        Guarantees are primarily fee-based, with guarantee fee income on limit. Funding and
        operating cost use a product-specific exposure base.
        """
    )
    with st.expander("Row-level economics"):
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
                    "tax_cost",
                    "capital_required",
                    "risk_adjusted_return",
                    "raroc",
                ]
            ].head(100),
            width="stretch",
        )

with variants_tab:
    purpose(
        "Compare expected, refreshed projected, and realized illustrative RAROC views. "
        "The realized view is generated from synthetic fields only."
    )
    ex_ante = calculate_ex_ante_raroc(filtered)
    ex_post = calculate_ex_post_projected_raroc(filtered)
    realized = calculate_realized_raroc(filtered)
    variant_summary = (
        pd.concat(
            [
                ex_ante[["raroc_variant", "raroc", "risk_adjusted_return", "capital_required"]],
                ex_post[["raroc_variant", "raroc", "risk_adjusted_return", "capital_required"]],
                realized[["raroc_variant", "raroc", "risk_adjusted_return", "capital_required"]],
            ],
            ignore_index=True,
        )
        .groupby("raroc_variant")
        .agg(
            average_raroc=("raroc", "mean"),
            total_risk_adjusted_return=("risk_adjusted_return", "sum"),
            capital_required=("capital_required", "sum"),
        )
        .sort_index()
    )
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.dataframe(
            variant_summary.style.format(
                {
                    "average_raroc": "{:.2%}",
                    "total_risk_adjusted_return": "{:,.0f}",
                    "capital_required": "{:,.0f}",
                }
            ),
            width="stretch",
        )
    with col2:
        two_column_bar(
            "Average RAROC by variant",
            variant_summary[["average_raroc"]],
            "Ex-post projected and realized illustrative values are synthetic, not observed results.",
        )
    panel(
        """
        <strong>Interpretation:</strong> Ex-ante uses expected synthetic inputs. Ex-post projected
        refreshes selected assumptions such as PD, LGD, FTP, operating cost, and revolver utilization.
        Realized illustrative values are generated when actual realized fields are absent.
        """
    )

with pricing_tab:
    purpose(
        "Translate economics into required price, booked price, and pricing gap. "
        "Positive gap means booked synthetic price is above simplified required price."
    )
    col1, col2 = st.columns([1.1, 1])
    with col1:
        product_summary_display = (
            product_summary.reset_index()
            .rename(
                columns={
                    "product_type": "Product type",
                    "row_count": "Rows",
                    "total_exposure_base": "Exposure",
                    "total_income": "Income",
                    "average_raroc": "Avg RAROC",
                    "average_pricing_gap_bps": "Avg gap bps",
                }
            )
        )
        st.dataframe(
            product_summary_display.style.format(
                {
                    "Exposure": "{:,.0f}",
                    "Income": "{:,.0f}",
                    "Avg RAROC": "{:.2%}",
                    "Avg gap bps": "{:,.1f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    with col2:
        gap_by_product = product_summary[["average_pricing_gap_bps"]].sort_values(
            "average_pricing_gap_bps"
        )
        two_column_bar(
            "Pricing gap by product type",
            gap_by_product,
            "Average booked price minus simplified required price, in basis points.",
        )
    pricing_components = row_decomposition[
        [
            "funding_component_bps",
            "operating_component_bps",
            "risk_component_bps",
            "capital_return_component_bps",
        ]
    ].mean()
    two_column_bar(
        "Average required-price components",
        pricing_components,
        "Portfolio average basis-point components used to derive required price.",
    )
    with st.expander("Row-level pricing decomposition"):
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
            width="stretch",
        )

with scenarios_tab:
    purpose(
        "Scenario comparison for the selected synthetic stress or price movement, including before/after "
        "metrics and sector ranking."
    )
    panel(f"<strong>{selected_scenario_name}</strong><br>{SCENARIO_NOTES[selected_scenario_name]}")
    scenario_summary = scenario_comparison.loc[
        [
            "total_income",
            "funding_cost",
            "operating_cost",
            "expected_loss",
            "risk_adjusted_return",
            "capital_required",
            "average_raroc",
            "below_hurdle_exposure",
            "average_pricing_gap_bps",
        ]
    ].rename_axis("metric")
    st.dataframe(
        scenario_summary.style.format(
            {
                "before": "{:,.2f}",
                "after": "{:,.2f}",
                "delta": "{:+,.2f}",
            }
        ),
        width="stretch",
    )
    col1, col2 = st.columns(2)
    with col1:
        two_column_bar(
            "Risk-adjusted return impact by sector",
            scenario_ranking.set_index("sector")[["risk_adjusted_return_impact"]],
            "Positive bars indicate higher synthetic risk-adjusted return after scenario.",
        )
    with col2:
        st.dataframe(
            scenario_ranking.style.format(
                {
                    "base_raroc": "{:.2%}",
                    "scenario_raroc": "{:.2%}",
                    "raroc_change": "{:+.2%}",
                    "base_risk_adjusted_return": "{:,.0f}",
                    "scenario_risk_adjusted_return": "{:,.0f}",
                    "risk_adjusted_return_impact": "{:+,.0f}",
                }
            ),
            width="stretch",
        )

with dq_tab:
    purpose(
        "Synthetic input-quality caveats grouped by severity. This is educational validation only, "
        "not production model or data certification."
    )
    dq_counts = (
        dq_summary.assign(status=dq_summary["failed_rows"].gt(0).map({True: "Has failed rows", False: "Clear"}))
        .groupby(["severity", "status"])
        .size()
        .unstack(fill_value=0)
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        card("Checks run", f"{len(dq_summary)}", "Public-safe checks")
    with col2:
        card("Checks with failures", f"{int((dq_summary['failed_rows'] > 0).sum())}", "At least one failed row", "warning")
    with col3:
        card("Failed rows", f"{int(dq_summary['failed_rows'].sum()):,}", "Across all checks", "warning" if dq_summary["failed_rows"].sum() else "positive")
    st.dataframe(dq_counts, width="stretch")
    st.dataframe(dq_summary.sort_values(["severity", "failed_rows"], ascending=[True, False]), width="stretch")

with flowcharts_tab:
    purpose(
        "Readable process diagrams for the public-safe pricing workflow and simplified RAROC formula chain."
    )
    st.subheader("Price calibration flow")
    st.write("Synthetic records move from portfolio setup through data-quality caveats, economics, scenario comparison, memo, and monitoring discussion.")
    st.graphviz_chart(PRICE_CALIBRATION_DOT, width="stretch")
    st.subheader("RAROC formula flow")
    st.write("Income, funding cost, operating cost, expected loss, tax, and capital feed simplified RAROC and pricing gap.")
    st.graphviz_chart(RAROC_FORMULA_DOT, width="stretch")

with memo_tab:
    purpose(
        "Copy-friendly stakeholder memo generated from the selected synthetic scenario. "
        "It remains generic and educational by design."
    )
    st.markdown('<div class="riva-panel">', unsafe_allow_html=True)
    st.markdown(memo)
    st.markdown("</div>", unsafe_allow_html=True)

with methodology_tab:
    purpose(
        "Concise methodology reference for formulas, terms, and public-safety boundaries."
    )
    col1, col2 = st.columns(2)
    with col1:
        panel(
            """
            <strong>RAROC</strong><br>
            Risk-adjusted return / Capital required
            """
        )
        panel(
            """
            <strong>Risk-adjusted return</strong><br>
            Total income - Funding cost - Operating cost - Expected loss - Tax cost
            """
        )
    with col2:
        panel(
            """
            <strong>Required price bps</strong><br>
            Funding component + Operating component + Risk component + Capital-return component
            """
        )
        panel(
            """
            <strong>Pricing gap bps</strong><br>
            Booked price - Required price
            """
        )
    with st.expander("Glossary"):
        st.markdown(
            """
            - **Risk-adjusted return:** simplified income after funding cost, operating cost, expected loss, and tax.
            - **Capital required:** synthetic pricing capital scaled into a simplified management-capital proxy.
            - **RAROC:** risk-adjusted return divided by capital required.
            - **Pricing gap:** booked synthetic price minus simplified required price.
            - **Data-quality caveat:** input issue that can distort interpretation in an educational setting.
            """
        )
    with st.expander("Public-safety limitation"):
        st.write(DISCLAIMER)
    st.markdown(
        "Methodology references: `docs/raroc_methodology_public.md` and "
        "`docs/source_raroc_public_educational_guide.md`."
    )
