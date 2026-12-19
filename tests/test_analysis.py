import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analysis import campaign_channel_analysis
from analysis import campaign_bootstrap
from analysis import customer_summary
from analysis import retention_snapshot


def sample_campaigns():
    return pd.DataFrame(
        {
            "source_row_id": [1, 2, 3, 4],
            "campaign_name": ["A", "B", "C", "D"],
            "category": ["social", "social", "search", "search"],
            "spend_inr": [100.0, 200.0, 100.0, 300.0],
            "revenue_inr": [250.0, 150.0, 200.0, 600.0],
            "impressions": [1000, 2000, 1000, 3000],
            "clicks": [100, 100, 50, 150],
            "leads": [20, 10, 10, 30],
            "orders": [5, 2, 4, 10],
        }
    )


def test_campaign_channel_analysis_returns_profit_and_roi():
    grouped, detail = campaign_channel_analysis(sample_campaigns())
    social = grouped[grouped["category"] == "social"].iloc[0]
    assert social["profit_inr"] == 100.0
    assert social["roi"] == 100.0 / 300.0
    assert len(detail) == 4


def test_campaign_bootstrap_has_expected_columns():
    result = campaign_bootstrap(sample_campaigns(), iterations=100)
    assert set(result.columns) >= {"category", "observed_roi", "roi_p05", "roi_p95"}


def test_customer_summary_calculates_churn_rate():
    customers = pd.DataFrame(
        {
            "customer_id": ["C1", "C2", "C3"],
            "acquisition_channel": ["Social", "Social", "Search"],
            "total_spend_inr": [100.0, 200.0, 300.0],
            "total_orders": [1, 2, 3],
            "churned": [True, False, True],
        }
    )
    result = customer_summary(customers)
    social = result[result["acquisition_channel"] == "Social"].iloc[0]
    assert social["churn_rate"] == 0.5


def test_retention_snapshot_month_zero_is_complete():
    orders = pd.DataFrame(
        {
            "customer_id": ["C1", "C1", "C2"],
            "order_date": pd.to_datetime(["2024-01-10", "2024-02-10", "2024-01-20"]),
        }
    )
    result = retention_snapshot(orders)
    month_zero = result[result["cohort_index"] == 0]
    assert (month_zero["retention_rate"] == 1.0).all()
