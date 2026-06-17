import pandas as pd

from riva.memo_generator import generate_stakeholder_memo


def test_memo_generator_includes_required_sections_and_disclaimer():
    comparison = pd.DataFrame(
        {
            "before": {
                "total_expected_loss": 8_000.0,
                "total_gross_income": 10_000.0,
                "average_raroc": 0.02,
            },
            "after": {
                "total_expected_loss": 8_000.0,
                "total_gross_income": 12_500.0,
                "average_raroc": 0.045,
            },
            "delta": {
                "total_expected_loss": 0.0,
                "total_gross_income": 2_500.0,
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
        "Decision needed",
        "Key finding",
        "Main RAROC driver",
        "Expected loss impact",
        "Income impact",
        "Data quality caveat",
        "Recommendation",
        "Next action",
        "Limitation disclaimer",
    ]
    for heading in required_headings:
        assert f"## {heading}" in memo

    assert "synthetic educational simulator" in memo
    assert "not investment advice" in memo
    assert "not a bank production model" in memo
