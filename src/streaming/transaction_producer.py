
import csv
import json
import time
from pathlib import Path
from kafka import KafkaProducer

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data/raw/transactions.csv"

producer = KafkaProducer(
    bootstrap_servers=["localhost:9092"],
    key_serializer=lambda key: key.encode("utf-8"),
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    acks="all"
)

cycle = 0

try:
    while True:
        sent = 0

        with INPUT_FILE.open("r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                row["amount"] = int(row["amount"])

                producer.send(
                    "transactions",
                    key=row["account_id"],
                    value=row
                )
                sent += 1
                time.sleep(0.001)

        producer.flush()
        cycle += 1
        print(f"Cycle {cycle}: published {sent:,} events")

except KeyboardInterrupt:
    print("\nProducer stopped.")

finally:
    producer.flush()
    producer.close()
