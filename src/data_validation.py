from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def read_csv(relative_path: str) -> pd.DataFrame:
    return pd.read_csv(RAW / relative_path)


def validate_core_data() -> dict:
    customers = read_csv("dataset/customers.csv")
    orders = read_csv("dataset/orders.csv")
    campaigns = read_csv("option-spending/Marketing.csv")

    expected = {
        "customers": {"customer_id", "registration_date", "acquisition_channel", "churned"},
        "orders": {"order_id", "customer_id", "order_date", "total_amount_inr"},
        "campaigns": {
            "c_date",
            "campaign_name",
            "category",
            "campaign_id",
            "impressions",
            "mark_spent_inr",
            "clicks",
            "leads",
            "orders",
            "revenue_inr",
        },
    }

    frames = {
        "customers": customers,
        "orders": orders,
        "campaigns": campaigns,
    }

    errors = []
    for name, frame in frames.items():
        missing = expected[name] - set(frame.columns)
        if missing:
            errors.append(f"{name}: missing columns {sorted(missing)}")

    if "customer_id" in customers:
        if customers["customer_id"].duplicated().any():
            errors.append("customers: duplicate customer_id values")
    if "order_id" in orders:
        if orders["order_id"].duplicated().any():
            errors.append("orders: duplicate order_id values")
    if "customer_id" in orders and "customer_id" in customers:
        orphan_count = (~orders["customer_id"].isin(customers["customer_id"])).sum()
        if orphan_count:
            errors.append(f"orders: {orphan_count} orphan customer_id values")

    numeric_campaign_columns = ["impressions", "mark_spent_inr", "clicks", "leads", "orders", "revenue_inr"]
    present_campaign_columns = [column for column in numeric_campaign_columns if column in campaigns]
    if present_campaign_columns:
        negative = (campaigns[present_campaign_columns] < 0).sum().sum()
        if negative:
            errors.append(f"campaigns: {negative} negative metric values")

    return {
        "customer_rows": len(customers),
        "order_rows": len(orders),
        "campaign_rows": len(campaigns),
        "errors": errors,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(validate_core_data(), indent=2))
