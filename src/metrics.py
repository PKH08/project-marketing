from pathlib import Path

import pandas as pd

from data_validation import ROOT
from transform import load_and_transform


PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"


def campaign_metrics(campaigns: pd.DataFrame) -> pd.DataFrame:
    metrics = campaigns.copy()
    metrics["roi"] = (metrics["revenue_inr"] - metrics["spend_inr"]) / metrics["spend_inr"]
    metrics["profit_inr"] = metrics["revenue_inr"] - metrics["spend_inr"]
    metrics["click_through_rate"] = metrics["clicks"] / metrics["impressions"]
    metrics["lead_conversion_rate"] = metrics["leads"] / metrics["clicks"].replace(0, pd.NA)
    metrics["lead_to_order_rate"] = metrics["orders"] / metrics["leads"].replace(0, pd.NA)
    metrics["cost_per_order"] = metrics["spend_inr"] / metrics["orders"].replace(0, pd.NA)
    metrics["cost_per_lead"] = metrics["spend_inr"] / metrics["leads"].replace(0, pd.NA)
    return metrics


def cohort_retention(orders: pd.DataFrame) -> pd.DataFrame:
    first_purchase = (
        orders.groupby("customer_id", as_index=False)["order_date"]
        .min()
        .rename(columns={"order_date": "cohort_month"})
    )
    first_purchase["cohort_month"] = first_purchase["cohort_month"].dt.to_period("M").dt.to_timestamp()

    activity = orders[["customer_id", "order_date"]].copy()
    activity["activity_month"] = activity["order_date"].dt.to_period("M").dt.to_timestamp()
    activity = activity.merge(first_purchase, on="customer_id", how="inner")
    activity["cohort_index"] = (
        (activity["activity_month"].dt.year - activity["cohort_month"].dt.year) * 12
        + activity["activity_month"].dt.month
        - activity["cohort_month"].dt.month
    )

    active = activity.groupby(["cohort_month", "cohort_index"], as_index=False)["customer_id"].nunique()
    cohort_sizes = first_purchase.groupby("cohort_month", as_index=False)["customer_id"].nunique()
    cohort_sizes = cohort_sizes.rename(columns={"customer_id": "cohort_size"})

    result = active.merge(cohort_sizes, on="cohort_month", how="left")
    result["active_customers"] = result["customer_id"]
    result["retention_rate"] = result["active_customers"] / result["cohort_size"]
    return result[
        ["cohort_month", "cohort_index", "cohort_size", "active_customers", "retention_rate"]
    ].sort_values(["cohort_month", "cohort_index"])


def reconcile_orders(orders: pd.DataFrame) -> dict:
    return {
        "order_count": int(len(orders)),
        "order_revenue_inr": float(orders["total_amount_inr"].sum()),
        "active_customers": int(orders["customer_id"].nunique()),
    }


def run() -> None:
    _, orders, campaigns = load_and_transform()
    REPORTS.mkdir(parents=True, exist_ok=True)

    campaign_kpis = campaign_metrics(campaigns)
    campaign_kpis.to_csv(REPORTS / "campaign_kpis.csv", index=False)

    retention = cohort_retention(orders)
    retention.to_csv(REPORTS / "cohort_retention.csv", index=False)

    reconciliation = reconcile_orders(orders)
    pd.DataFrame([reconciliation]).to_csv(REPORTS / "order_reconciliation.csv", index=False)


if __name__ == "__main__":
    run()
