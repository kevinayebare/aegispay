import csv
from pathlib import Path

DATA = Path("data/raw")


def load(name):
    with open(DATA / f"{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


customers = load("customers")
accounts = load("accounts")
merchants = load("merchants")
transactions = load("transactions")

customer_ids = {x["customer_id"] for x in customers}
account_ids = {x["account_id"] for x in accounts}
merchant_ids = {x["merchant_id"] for x in merchants}

errors = []

# Unique identifiers
for name, records, key in [
    ("customers", customers, "customer_id"),
    ("accounts", accounts, "account_id"),
    ("merchants", merchants, "merchant_id"),
    ("transactions", transactions, "transaction_id"),
]:
    ids = [r[key] for r in records]
    if len(ids) != len(set(ids)):
        errors.append(f"Duplicate IDs in {name}")

# Referential integrity
for account in accounts:
    if account["customer_id"] not in customer_ids:
        errors.append("Account references unknown customer")

for tx in transactions:
    if tx["customer_id"] not in customer_ids:
        errors.append("Transaction references unknown customer")

    if tx["account_id"] not in account_ids:
        errors.append("Transaction references unknown account")

    if tx["transaction_type"] == "payment":
        if tx["merchant_id"] not in merchant_ids:
            errors.append("Payment references unknown merchant")
    elif tx["merchant_id"]:
        errors.append("Non-payment has a merchant ID")

    if int(tx["amount"]) <= 0:
        errors.append("Invalid transaction amount")

if errors:
    print(f"FAILED: {len(errors)} validation errors")
    for error in errors[:20]:
        print("-", error)
else:
    print("PASSED: All data integrity checks.")
