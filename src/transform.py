from pathlib import Path

import pandas as pd

from data_validation import ROOT, RAW


PROCESSED = ROOT / "data" / "processed"


def load_and_transform() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    customers = pd.read_csv(RAW / "dataset" / "customers.csv")
    orders = pd.read_csv(RAW / "dataset" / "orders.csv")
    campaign_source = pd.read_csv(RAW / "option-spending" / "Marketing.csv")

    customers["registration_date"] = pd.to_datetime(customers["registration_date"], errors="raise")
    customers["newsletter_subscribed"] = customers["newsletter_subscribed"].astype("boolean")
    customers["churned"] = customers["churned"].astype("boolean")

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="raise")
    orders["delivery_date"] = pd.to_datetime(orders["delivery_date"], errors="coerce")
    orders["returned"] = orders["returned"].astype("boolean")
    orders["is_repeat_customer"] = orders["is_repeat_customer"].astype("boolean")

    campaigns = campaign_source.rename(
        columns={
            "id": "source_row_id",
            "c_date": "campaign_date",
            "mark_spent_inr": "spend_inr",
            "revenue_inr": "revenue_inr",
        }
    )
    campaigns["campaign_date"] = pd.to_datetime(campaigns["campaign_date"], errors="raise")

    PROCESSED.mkdir(parents=True, exist_ok=True)
    customers.to_csv(PROCESSED / "customers.csv", index=False, na_rep="")
    orders.to_csv(PROCESSED / "orders.csv", index=False, na_rep="")
    campaigns.to_csv(PROCESSED / "campaigns.csv", index=False, na_rep="")

    return customers, orders, campaigns


if __name__ == "__main__":
    load_and_transform()
    print(f"Processed files written to {PROCESSED}")
