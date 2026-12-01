
import requests
import json
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://api.frankfurter.dev/v2/rates"
BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "data" / "external"

def fetch_exchange_rates():
    params = {
        "base": "USD",
        "quotes": "EUR,GBP,UGX"
    }

    response = requests.get(API_URL, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()
    if not data:
        raise ValueError("API returned no exchange rates")

    returned = {row["quote"] for row in data}
    expected = {"EUR", "GBP", "UGX"}

    missing = expected - returned

    if missing:
        raise ValueError(f"Missing currencies: {missing}")

    for row in data:
        row["ingested_at"] = datetime.now(timezone.utc).isoformat()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"exchange_rates_{data[0]['date']}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Successfully ingested exchange rates.")
    print(f"Rates date: {data[0]['date']}")
    print(f"Saved to: {output_file}")

if __name__ == "__main__":
    fetch_exchange_rates()
