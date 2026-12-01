
import json
from collections import Counter
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers=["localhost:9092"],
    group_id="aegispay-live-analytics",
    auto_offset_reset="latest",
    enable_auto_commit=False,
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

statuses = Counter()
channels = Counter()
total_value = 0
count = 0

try:
    print("Listening for live transactions... Press Ctrl+C to stop.")

    for message in consumer:
        transaction = message.value

        count += 1
        statuses[transaction["status"]] += 1
        channels[transaction["channel"]] += 1

        if transaction["status"] == "successful":
            total_value += transaction["amount"]

        if count % 1000 == 0:
            consumer.commit()

            successful = statuses["successful"]
            success_rate = successful / count * 100

            print(
                f"Processed: {count:,} | "
                f"Success rate: {success_rate:.2f}% | "
                f"Successful value: UGX {total_value:,.0f}"
            )

except KeyboardInterrupt:
    print("\nConsumer stopped.")

finally:
    consumer.commit()
    consumer.close()

    print(f"\nTotal processed: {count:,}")
    print(f"Statuses: {dict(statuses)}")
    print(f"Channels: {dict(channels)}")
    print(f"Successful value: UGX {total_value:,.0f}")
