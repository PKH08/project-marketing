from pathlib import Path

import pandas as pd

from currency import USD_TO_INR


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def convert_columns(frame: pd.DataFrame, column_names: list[str]) -> pd.DataFrame:
    converted = frame.copy()
    for column in column_names:
        if column in converted.columns:
            converted[column] = converted[column].mul(USD_TO_INR).round(2)
    return converted


def rename_usd_suffix(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.rename(
        columns={
            column: column.replace("_usd", "_inr")
            for column in frame.columns
            if column.endswith("_usd")
        }
    )


def convert_raw_datasets() -> dict[str, int]:
    conversions = {
        RAW / "dataset" / "customers.csv": [
            "total_spend_usd",
            "avg_order_value_usd",
        ],
        RAW / "dataset" / "orders.csv": [
            "unit_price_usd",
            "subtotal_usd",
            "discount_amount_usd",
            "shipping_fee_usd",
            "tax_amount_usd",
            "total_amount_usd",
        ],
        RAW / "dataset" / "monthly_revenue.csv": [
            "revenue_usd",
            "avg_order_value",
        ],
        RAW / "dataset" / "product_summary.csv": [
            "total_revenue_usd",
            "avg_price",
        ],
        RAW / "option-clicks" / "KAG_conversion_data.csv": ["Spent"],
        RAW / "option-spending" / "Marketing.csv": ["mark_spent", "revenue"],
        RAW / "segmentation" / "E-commerce_Customer_Segmentation_2026.csv": [
            "avg_order_value_usd",
            "total_spent_usd",
            "customer_lifetime_value_usd",
            "customer_acquisition_cost_usd",
            "customer_profitability_usd",
        ],
    }

    counts = {}
    for path, money_columns in conversions.items():
        frame = pd.read_csv(path)
        frame = convert_columns(frame, money_columns)

        rename_map = {}
        for column in money_columns:
            if column.endswith("_usd"):
                rename_map[column] = column.replace("_usd", "_inr")
        if path.name == "Marketing.csv":
            rename_map.update({"mark_spent": "mark_spent_inr", "revenue": "revenue_inr"})
        if path.name == "KAG_conversion_data.csv":
            rename_map["Spent"] = "Spent_inr"
        if path.name == "monthly_revenue.csv":
            rename_map.update({"revenue_usd": "revenue_inr", "avg_order_value": "avg_order_value_inr"})
        if path.name == "product_summary.csv":
            rename_map.update({"total_revenue_usd": "total_revenue_inr", "avg_price": "avg_price_inr"})

        frame = frame.rename(columns=rename_map)
        frame.to_csv(path, index=False)
        counts[str(path.relative_to(ROOT))] = len(frame)
    return counts


if __name__ == "__main__":
    import json

    print(
        json.dumps(
            {
                "exchange_rate_usd_to_inr": USD_TO_INR,
                "converted": convert_raw_datasets(),
            },
            indent=2,
        )
    )
