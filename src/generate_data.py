
import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from faker import Faker


def build_dataset(output_dir, transaction_count=10_000, seed=42):
    rng = random.Random(seed)
    fake = Faker()
    fake.seed_instance(seed)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    customers = [
        {
            "customer_id": f"CUST-{i:05d}",
            "full_name": fake.name(),
            "email": fake.email(),
            "country": "UG",
            "created_at": fake.date_time_between(
                start_date="-3y", end_date="now",
                tzinfo=timezone.utc
            ).isoformat(),
        }
        for i in range(1, 251)
    ]

    accounts = [
        {
            "account_id": f"ACC-{i:05d}",
            "customer_id": customers[i - 1]["customer_id"],
            "currency": "UGX",
            "account_type": rng.choice(["wallet", "savings"]),
        }
        for i in range(1, 251)
    ]

    merchants = [
        {
            "merchant_id": f"MER-{i:04d}",
            "merchant_name": fake.company(),
            "category": rng.choice([
                "retail", "groceries", "transport",
                "utilities", "hospitality"
            ]),
        }
        for i in range(1, 31)
    ]

    transaction_types = ["payment", "transfer", "withdrawal", "deposit"]
    statuses = ["successful", "failed", "reversed"]

    now = datetime.now(timezone.utc)
    transactions = []

    for _ in range(transaction_count):
        account = rng.choice(accounts)
        transaction_type = rng.choice(transaction_types)

        merchant_id = (
            rng.choice(merchants)["merchant_id"]
            if transaction_type == "payment"
            else ""
        )

        transactions.append({
            "transaction_id": str(uuid4()),
            "customer_id": account["customer_id"],
            "account_id": account["account_id"],
            "merchant_id": merchant_id,
            "transaction_type": transaction_type,
            "amount": rng.randint(1_000, 2_000_000),
            "currency": "UGX",
            "channel": rng.choice([
                "mobile_app", "agent", "web"
            ]),
            "status": rng.choices(
                statuses, weights=[92, 5, 3], k=1
            )[0],
            "created_at": (
                now - timedelta(
                    seconds=rng.randint(0, 90 * 24 * 3600)
                )
            ).isoformat(),
        })

    datasets = {
        "customers": customers,
        "accounts": accounts,
        "merchants": merchants,
        "transactions": transactions,
    }

    for name, records in datasets.items():
        path = output_dir / f"{name}.csv"

        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)

        print(f"Created {path}: {len(records):,} records")

    return datasets


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--transactions", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/raw")

    args = parser.parse_args()

    if args.transactions < 1:
        parser.error("--transactions must be at least 1")

    build_dataset(args.output, args.transactions, args.seed)

