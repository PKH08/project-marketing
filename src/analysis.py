from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from data_validation import ROOT
from transform import load_and_transform


REPORTS = ROOT / "reports"
RANDOM_SEED = 42


def campaign_channel_analysis(campaigns: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    grouped = (
        campaigns.groupby("category", as_index=False)
        .agg(
            spend_inr=("spend_inr", "sum"),
            revenue_inr=("revenue_inr", "sum"),
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            leads=("leads", "sum"),
            orders=("orders", "sum"),
            campaign_count=("source_row_id", "nunique"),
        )
    )
    grouped["profit_inr"] = grouped["revenue_inr"] - grouped["spend_inr"]
    grouped["roi"] = grouped["profit_inr"] / grouped["spend_inr"].replace(0, np.nan)
    grouped["cost_per_order"] = grouped["spend_inr"] / grouped["orders"].replace(0, np.nan)
    grouped["cost_per_lead"] = grouped["spend_inr"] / grouped["leads"].replace(0, np.nan)
    grouped["lead_to_order_rate"] = grouped["orders"] / grouped["leads"].replace(0, np.nan)
    grouped["click_through_rate"] = grouped["clicks"] / grouped["impressions"].replace(0, np.nan)

    individual = campaigns.assign(
        roi=lambda frame: (frame["revenue_inr"] - frame["spend_inr"])
        / frame["spend_inr"].replace(0, np.nan),
        profit_inr=lambda frame: frame["revenue_inr"] - frame["spend_inr"],
    )
    individual["campaign_key"] = (
        individual["campaign_name"].fillna("")
        + "|"
        + individual["source_row_id"].astype(str)
    )
    return grouped.sort_values("roi", ascending=False), individual


def campaign_bootstrap(campaigns: pd.DataFrame, iterations: int = 2000) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)
    rows = []

    for category, frame in campaigns.groupby("category"):
        roi_values = (
            frame["revenue_inr"].to_numpy(dtype=float)
            - frame["spend_inr"].to_numpy(dtype=float)
        ) / frame["spend_inr"].to_numpy(dtype=float)
        spend = frame["spend_inr"].to_numpy(dtype=float)
        revenue = frame["revenue_inr"].to_numpy(dtype=float)

        boot_roi = []
        boot_profit = []
        for _ in range(iterations):
            positions = rng.integers(0, len(frame), len(frame))
            category_spend = spend[positions].sum()
            category_revenue = revenue[positions].sum()
            boot_profit.append(category_revenue - category_spend)
            boot_roi.append(
                (category_revenue - category_spend) / category_spend
                if category_spend
                else np.nan
            )

        rows.append(
            {
                "category": category,
                "campaign_count": len(frame),
                "observed_profit_inr": float(revenue.sum() - spend.sum()),
                "profit_p05": float(np.percentile(boot_profit, 5)),
                "profit_p95": float(np.percentile(boot_profit, 95)),
                "observed_roi": float((revenue.sum() - spend.sum()) / spend.sum()),
                "roi_p05": float(np.percentile(boot_roi, 5)),
                "roi_p95": float(np.percentile(boot_roi, 95)),
            }
        )

    return pd.DataFrame(rows).sort_values("observed_roi", ascending=False)


def channel_roi_test(campaigns: pd.DataFrame) -> pd.DataFrame:
    categories = campaigns["category"].dropna().unique()
    rows = []

    for category in categories:
        other = campaigns.loc[campaigns["category"] != category]
        target = campaigns.loc[campaigns["category"] == category]
        target_roi = (
            (target["revenue_inr"] - target["spend_inr"])
            / target["spend_inr"].replace(0, np.nan)
        ).dropna()
        other_roi = (
            (other["revenue_inr"] - other["spend_inr"])
            / other["spend_inr"].replace(0, np.nan)
        ).dropna()

        if len(target_roi) < 2 or len(other_roi) < 2:
            continue

        statistic, p_value = stats.mannwhitneyu(
            target_roi,
            other_roi,
            alternative="two-sided",
        )
        pooled_std = np.sqrt(
            ((len(target_roi) - 1) * target_roi.var(ddof=1)
             + (len(other_roi) - 1) * other_roi.var(ddof=1))
            / (len(target_roi) + len(other_roi) - 2)
        )
        cohens_d = (
            (target_roi.mean() - other_roi.mean()) / pooled_std
            if pooled_std
            else np.nan
        )
        rows.append(
            {
                "category": category,
                "target_campaign_count": len(target_roi),
                "target_mean_roi": float(target_roi.mean()),
                "comparison_mean_roi": float(other_roi.mean()),
                "mann_whitney_p_value": float(p_value),
                "cohens_d": float(cohens_d),
            }
        )

    return pd.DataFrame(rows).sort_values("mann_whitney_p_value")


def customer_summary(customers: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        customers.groupby("acquisition_channel", as_index=False)
        .agg(
            customers=("customer_id", "nunique"),
            avg_total_spend_inr=("total_spend_inr", "mean"),
            avg_order_count=("total_orders", "mean"),
            churned_customers=("churned", "sum"),
        )
    )
    grouped["churn_rate"] = grouped["churned_customers"] / grouped["customers"]
    return grouped.sort_values("churn_rate", ascending=False)


def retention_snapshot(orders: pd.DataFrame) -> pd.DataFrame:
    first_purchase = (
        orders.groupby("customer_id", as_index=False)["order_date"]
        .min()
        .rename(columns={"order_date": "first_purchase"})
    )
    observed_end = orders["order_date"].max()

    first_purchase["cohort_month"] = first_purchase["first_purchase"].dt.to_period("M").dt.to_timestamp()
    eligible = first_purchase[first_purchase["cohort_month"] < observed_end.to_period("M").to_timestamp()]
    first_purchase_counts = eligible.groupby("cohort_month")["customer_id"].nunique()

    activity = orders[["customer_id", "order_date"]].merge(
        first_purchase[["customer_id", "cohort_month"]],
        on="customer_id",
        how="inner",
    )
    activity["activity_month"] = activity["order_date"].dt.to_period("M").dt.to_timestamp()
    activity["cohort_index"] = (
        (activity["activity_month"].dt.year - activity["cohort_month"].dt.year) * 12
        + activity["activity_month"].dt.month
        - activity["cohort_month"].dt.month
    )

    active = (
        activity.groupby(["cohort_month", "cohort_index"], as_index=False)["customer_id"]
        .nunique()
        .rename(columns={"customer_id": "active_customers"})
    )
    active["cohort_size"] = active["cohort_month"].map(first_purchase_counts)
    active["retention_rate"] = active["active_customers"] / active["cohort_size"]
    return active.sort_values(["cohort_month", "cohort_index"])


def run_analysis() -> dict:
    customers, orders, campaigns = load_and_transform()

    channel_summary, campaign_detail = campaign_channel_analysis(campaigns)
    bootstrap = campaign_bootstrap(campaigns)
    channel_tests = channel_roi_test(campaigns)
    customer_channels = customer_summary(customers)
    retention = retention_snapshot(orders)

    REPORTS.mkdir(parents=True, exist_ok=True)
    channel_summary.to_csv(REPORTS / "channel_summary.csv", index=False)
    campaign_detail.to_csv(REPORTS / "campaign_detail.csv", index=False)
    bootstrap.to_csv(REPORTS / "campaign_bootstrap.csv", index=False)
    channel_tests.to_csv(REPORTS / "channel_roi_tests.csv", index=False)
    customer_channels.to_csv(REPORTS / "customer_channel_summary.csv", index=False)
    retention.to_csv(REPORTS / "cohort_retention_analysis.csv", index=False)

    return {
        "campaign_categories": len(channel_summary),
        "campaign_rows": len(campaign_detail),
        "customer_channels": len(customer_channels),
        "cohort_rows": len(retention),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_analysis(), indent=2))
