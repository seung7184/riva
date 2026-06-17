import pandas as pd

from riva.dq_checks import run_data_quality_checks


def test_data_quality_checks_report_missing_pd_and_negative_ead():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "SME",
                "product_type": "Term Loan",
                "pd": None,
                "lgd": 0.40,
                "outstanding": 1_000_000.0,
                "limit": 1_100_000.0,
                "headroom": 100_000.0,
                "utilization": 1_000_000.0 / 1_100_000.0,
                "ead": 1_000_000.0,
                "ead_1y": 1_000_000.0,
                "margin_bps": 150.0,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
                "capital_required": 100_000.0,
                "source_date": "2026-01-31",
            },
            {
                "client_id": "SYN-2",
                "sector": "CRE",
                "product_type": "Term Loan",
                "pd": 0.03,
                "lgd": 0.50,
                "outstanding": -25.0,
                "limit": 500_000.0,
                "headroom": 500_025.0,
                "utilization": -25.0 / 500_000.0,
                "ead": -25.0,
                "ead_1y": -25.0,
                "margin_bps": 180.0,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
                "capital_required": 100_000.0,
                "source_date": "2026-01-31",
            },
        ]
    )

    result = run_data_quality_checks(portfolio, as_of_date="2026-02-15")

    failures = result.set_index("check_name")["failed_rows"].to_dict()
    assert failures["Missing PD"] == 1
    assert failures["Negative outstanding"] == 1
    assert failures["Missing EAD / EAD_1Y"] == 0


def test_data_quality_checks_report_duplicate_client_and_stale_source_date():
    portfolio = pd.DataFrame(
        [
            {
                "client_id": "SYN-1",
                "sector": "SME",
                "product_type": "Revolving Credit Line",
                "pd": 0.02,
                "lgd": 0.40,
                "outstanding": 1_000_000.0,
                "limit": 900_000.0,
                "headroom": -100_000.0,
                "utilization": 1_000_000.0 / 900_000.0,
                "ead": 1_000_000.0,
                "ead_1y": 1_000_000.0,
                "margin_bps": 150.0,
                "commitment_fee_bps": None,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
                "capital_required": 100_000.0,
                "source_date": "2025-11-01",
            },
            {
                "client_id": "SYN-1",
                "sector": "CRE",
                "product_type": "Guarantee",
                "pd": 0.03,
                "lgd": 0.50,
                "outstanding": 0.0,
                "limit": 2_000_000.0,
                "headroom": 2_000_000.0,
                "utilization": 0.0,
                "ead": 2_000_000.0,
                "ead_1y": 1_000_000.0,
                "margin_bps": 180.0,
                "guarantee_fee_bps": None,
                "ftp_bps": 50.0,
                "operating_cost_bps": 20.0,
                "tax_rate": 0.25,
                "pricing_capital": 80_000.0,
                "capital_scaling_factor": 1.25,
                "capital_required": 100_000.0,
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
    assert failures["Limit below outstanding"] == 1
    assert failures["Utilization out of range"] == 1
    assert failures["Missing product-specific fee"] == 2
    assert set(result.columns) == {
        "check_name",
        "severity",
        "failed_rows",
        "business_risk",
        "recommendation",
    }
