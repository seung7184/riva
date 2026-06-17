import pandas as pd

from riva.dq_checks import run_data_quality_checks


def test_data_quality_checks_report_missing_pd_and_negative_ead():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "SME",
                "pd": None,
                "lgd": 0.40,
                "ead": 1_000_000.0,
                "margin_bps": 150.0,
                "source_date": "2026-01-31",
            },
            {
                "client_id": "SYN-2",
                "sector": "CRE",
                "pd": 0.03,
                "lgd": 0.50,
                "ead": -25.0,
                "margin_bps": 180.0,
                "source_date": "2026-01-31",
            },
        ]
    )

    result = run_data_quality_checks(portfolio, as_of_date="2026-02-15")

    failures = result.set_index("check_name")["failed_rows"].to_dict()
    assert failures["Missing PD"] == 1
    assert failures["Negative EAD"] == 1


def test_data_quality_checks_report_duplicate_client_and_stale_source_date():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "SME",
                "pd": 0.02,
                "lgd": 0.40,
                "ead": 1_000_000.0,
                "margin_bps": 150.0,
                "source_date": "2025-11-01",
            },
            {
                "client_id": "SYN-1",
                "sector": "CRE",
                "pd": 0.03,
                "lgd": 0.50,
                "ead": 2_000_000.0,
                "margin_bps": 180.0,
                "source_date": "2026-02-01",
            },
        ]
    )

    result = run_data_quality_checks(
        portfolio, as_of_date="2026-02-15", stale_days=60
    )

    failures = result.set_index("check_name")["failed_rows"].to_dict()
    assert failures["Duplicate client_id"] == 2
    assert failures["Stale source_date"] == 1
    assert set(result.columns) == {
        "check_name",
        "severity",
        "failed_rows",
        "business_risk",
        "recommendation",
    }
