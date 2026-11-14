import csv
import json
from datetime import datetime
from pathlib import Path

import redis
from fastapi import FastAPI, HTTPException

from . import db_client


app = FastAPI(
    title="Distributed IDS Backend",
    version="0.2"
)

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

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "backend-api"
    }


@app.get("/circuit-breaker/status")
def circuit_breaker_status():
    # Shows the Backend -> DB Manager circuit state (for demo and testing)
    return db_client.breaker_status()


@app.post("/simulate")
def simulate_events():

    try:
        redis_client.ping()
    except redis.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Redis is not available"
        )

    published_events = []

    with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for number, row in enumerate(reader, start=1):

            features = {
                feature: float(row[feature])
                for feature in FEATURES
            }

            event = {
                "event_id": row["event_id"],
                "timestamp": datetime.now().isoformat(
                    timespec="seconds"
                ),
                "features": features
            }

            redis_client.publish(
                CHANNEL,
                json.dumps(event)
            )

            published_events.append(event["event_id"])

            if number == 5:
                break

    return {
            "status": "completed",
            "channel": CHANNEL,
            "published_count": len(published_events),
            "events": published_events
        }

# Read routes: Backend -> REST -> DB Manager API (8001) -> MySQL.
# The Backend never queries MySQL directly.

@app.get("/network_events")
def retrieve_networkevents():
    return db_client.get_from_db_manager("/network_events")


@app.get("/detections")
def retrieve_detections():
    return db_client.get_from_db_manager("/detections")


@app.get("/alerts")
def retrieve_alerts():
    return db_client.get_from_db_manager("/alerts")
