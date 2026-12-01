
import json
from collections import Counter
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers=["localhost:9092"],
    group_id="aegispay-analytics-test",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    consumer_timeout_ms=10000
)

from collections import Counter

statuses = Counter()
channels = Counter()
total_value = 0
count = 0

try:
    for message in consumer:
        transaction = message.value

        count += 1
        statuses[transaction["status"]] += 1
        channels[transaction["channel"]] += 1

        if transaction["status"] == "successful":
            total_value += transaction["amount"]

        if count >= 10_000:
            break

    consumer.commit()

    successful = statuses["successful"]
    success_rate = (successful / count * 100) if count else 0

    print(f"Total transactions: {count:,}")
    print(f"Status distribution: {dict(statuses)}")
    print(f"Channel distribution: {dict(channels)}")
    print(f"Successful transaction value: UGX {total_value:,.0f}")
    print(f"Success rate: {success_rate:.2f}%")

finally:
    consumer.close()
