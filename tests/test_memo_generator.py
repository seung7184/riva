import pandas as pd

from riva.memo_generator import generate_stakeholder_memo


def test_memo_generator_includes_required_sections_and_disclaimer():
    comparison = pd.DataFrame(
        {
            "before": {
                "total_expected_loss": 8_000.0,
                "total_income": 10_000.0,
                "funding_cost": 5_000.0,
                "operating_cost": 2_000.0,
                "risk_adjusted_return": -5_000.0,
                "capital_required": 100_000.0,
                "average_pricing_gap_bps": -25.0,
                "average_raroc": 0.02,
            },
            "after": {
                "total_expected_loss": 8_000.0,
                "total_income": 12_500.0,
                "funding_cost": 5_000.0,
                "operating_cost": 2_000.0,
                "risk_adjusted_return": -2_500.0,
                "capital_required": 100_000.0,
                "average_pricing_gap_bps": 0.0,
                "average_raroc": 0.045,
            },
            "delta": {
                "total_expected_loss": 0.0,
                "total_income": 2_500.0,
                "funding_cost": 0.0,
                "operating_cost": 0.0,
                "risk_adjusted_return": 2_500.0,
                "capital_required": 0.0,
                "average_pricing_gap_bps": 25.0,
                "average_raroc": 0.025,
            },
        }
    )
    dq_summary = pd.DataFrame(
        [
            {
                "check_name": "Missing PD",
                "severity": "High",
                "failed_rows": 0,
                "business_risk": "Missing default risk input.",
                "recommendation": "Confirm PD completeness.",
            }
        ]
    )

    memo = generate_stakeholder_memo(
        scenario_name="Agriculture +25 bps margin",
        comparison=comparison,
        dq_summary=dq_summary,
    )

    required_headings = [
        "Decision context",
        "Key finding",
        "Main RAROC driver",
        "Income impact",
        "Funding cost impact",
        "Operating cost impact",
        "Expected loss impact",
        "Capital impact",
        "Pricing gap",
        "Data quality caveat",
        "Recommendation",
        "Monitoring / back-testing note",
        "Limitations and public-safety disclaimer",
    ]
    for heading in required_headings:
        assert f"## {heading}" in memo

    assert "synthetic educational simulator" in memo
    assert "not investment advice" in memo
    assert "not lending advice" in memo
    assert "not a bank production model" in memo
