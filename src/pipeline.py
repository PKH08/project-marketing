import argparse
import json
import os
from pathlib import Path

import psycopg

from data_validation import ROOT, validate_core_data
from metrics import reconcile_orders
from transform import load_and_transform


SQL = ROOT / "sql"


def split_sql(script: str) -> list[str]:
    return [statement.strip() for statement in script.split(";") if statement.strip()]


def execute_sql_file(connection: psycopg.Connection, path: Path) -> None:
    for statement in split_sql(path.read_text(encoding="utf-8")):
        connection.execute(statement)


def copy_csv(
    connection: psycopg.Connection,
    table_name: str,
    csv_path: Path,
    columns: list[str],
) -> int:
    count = sum(1 for _ in csv_path.open("r", encoding="utf-8")) - 1
    column_sql = ", ".join(columns)
    copy_sql = (
        f"COPY {table_name} ({column_sql}) FROM STDIN "
        "WITH (FORMAT CSV, HEADER TRUE, NULL '')"
    )
    with connection.cursor() as cursor:
        with cursor.copy(copy_sql) as copy:
            with csv_path.open("r", encoding="utf-8", newline="") as csv_file:
                for line in csv_file:
                    copy.write(line)
    return max(count, 0)


def load_postgres(dsn: str) -> dict[str, int]:
    customers, orders, campaigns = load_and_transform()

    customer_columns = list(customers.columns)
    order_columns = list(orders.columns)
    campaign_columns = list(campaigns.columns)

    with psycopg.connect(dsn) as connection:
        execute_sql_file(connection, SQL / "schema.sql")
        execute_sql_file(connection, SQL / "views.sql")

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE orders, customers, campaigns")

        counts = {
            "customers": copy_csv(
                connection,
                "customers",
                ROOT / "data" / "processed" / "customers.csv",
                customer_columns,
            ),
            "orders": copy_csv(
                connection,
                "orders",
                ROOT / "data" / "processed" / "orders.csv",
                order_columns,
            ),
            "campaigns": copy_csv(
                connection,
                "campaigns",
                ROOT / "data" / "processed" / "campaigns.csv",
                campaign_columns,
            ),
        }

    return counts


def reconcile(dsn: str) -> dict:
    _, orders, _ = load_and_transform()
    python_totals = reconcile_orders(orders)

    with psycopg.connect(dsn) as connection:
        row = connection.execute(
            "SELECT order_count, order_revenue_inr, active_customers "
            "FROM order_reconciliation"
        ).fetchone()

    postgres_totals = {
        "order_count": int(row[0]),
        "order_revenue_inr": float(row[1]),
        "active_customers": int(row[2]),
    }

    revenue_matches = abs(
        python_totals["order_revenue_inr"] - postgres_totals["order_revenue_inr"]
    ) < 0.01
    counts_match = (
        python_totals["order_count"] == postgres_totals["order_count"]
        and python_totals["active_customers"] == postgres_totals["active_customers"]
    )

    return {
        "python": python_totals,
        "postgres": postgres_totals,
        "counts_match": counts_match,
        "revenue_matches": revenue_matches,
    }


def run_pipeline(dsn: str | None = None) -> dict:
    validation = validate_core_data()
    if validation["errors"]:
        raise ValueError("; ".join(validation["errors"]))

    effective_dsn = dsn or os.getenv("DATABASE_URL")
    if not effective_dsn:
        raise ValueError(
            "A PostgreSQL DSN is required. Pass --dsn or set DATABASE_URL."
        )

    counts = load_postgres(effective_dsn)
    reconciliation = reconcile(effective_dsn)
    if not reconciliation["counts_match"] or not reconciliation["revenue_matches"]:
        raise RuntimeError(
            "Pipeline reconciliation failed: Python and PostgreSQL totals differ."
        )

    return {
        "validation": validation,
        "loaded": counts,
        "reconciliation": reconciliation,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the marketing analytics data pipeline")
    parser.add_argument("--dsn", help="PostgreSQL connection string")
    args = parser.parse_args()

    try:
        print(json.dumps(run_pipeline(args.dsn), indent=2, default=str))
    except (ValueError, RuntimeError, psycopg.Error) as error:
        parser.exit(1, f"Pipeline failed: {error}\n")


if __name__ == "__main__":
    main()
