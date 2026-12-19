import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from data_validation import validate_core_data
from metrics import campaign_metrics, cohort_retention


def test_validation_has_no_core_errors():
    report = validate_core_data()
    assert report["errors"] == []


def test_campaign_roi_calculation():
    campaigns = pd.DataFrame(
        {
            "spend_inr": [100.0, 50.0],
            "revenue_inr": [150.0, 25.0],
            "impressions": [1000, 500],
            "clicks": [100, 50],
            "leads": [10, 5],
            "orders": [2, 1],
        }
    )
    result = campaign_metrics(campaigns)
    assert result["roi"].tolist() == [0.5, -0.5]
    assert result["profit_inr"].tolist() == [50.0, -25.0]


def test_cohort_month_zero_is_100_percent():
    orders = pd.DataFrame(
        {
            "customer_id": ["C1", "C1", "C2"],
            "order_date": pd.to_datetime(["2024-01-10", "2024-02-10", "2024-01-20"]),
        }
    )
    result = cohort_retention(orders)
    month_zero = result[result["cohort_index"] == 0]
    assert (month_zero["retention_rate"] == 1.0).all()
