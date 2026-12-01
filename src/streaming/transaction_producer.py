
import csv
import json
from pathlib import Path
from kafka import KafkaProducer

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data/raw/transactions.csv"
TOPIC = "transactions"

producer = KafkaProducer(
    bootstrap_servers=["localhost:9092"],
    key_serializer=lambda key: key.encode("utf-8"),
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    acks="all"
)

errors = []
sent = 0

try:
    with INPUT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            # Keep transaction amounts numeric.
            row["amount"] = int(row["amount"])

            future = producer.send(
                TOPIC,
                key=row["account_id"],
                value=row
            )

            future.add_errback(errors.append)
            sent += 1

    producer.flush(timeout=60)

    if errors:
        raise RuntimeError(f"{len(errors)} messages failed")

    print(f"Successfully published {sent:,} transaction events.")

finally:
    producer.close()
