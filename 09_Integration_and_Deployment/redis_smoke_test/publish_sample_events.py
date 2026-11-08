import csv
import json
import time
from datetime import datetime
from pathlib import Path

import redis

CHANNEL = "network.events"

FEATURES = [
    "sttl",
    "ct_state_ttl",
    "rate",
    "dload",
    "dttl",
    "sload",
    "sbytes",
    "dmean",
    "ct_srv_dst",
    "smean",
    "dbytes",
    "ct_dst_src_ltm"
]

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT
    / "03_Data"
    / "Demo_Sample"
    / "demo_network_events.csv"
)


def create_event(row):
    features = {}

    for feature in FEATURES:
        features[feature] = float(row[feature])

    return {
        "event_id": row["event_id"],
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "features": features
    }


print("Distributed IDS - Network Event Publisher")
print("-----------------------------------------")
print(f"Using file: {DATA_FILE}\n")

with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for number, row in enumerate(reader, start=1):
        event = create_event(row)

        redis_client.publish(
            CHANNEL,
            json.dumps(event)
        )

        print(f"Published {event['event_id']} to {CHANNEL}")

        if number == 5:
            break

        time.sleep(1)

print("\nFinished publishing sample events.")