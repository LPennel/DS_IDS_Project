import csv
import json
from datetime import datetime
from pathlib import Path
import requests

import redis
from fastapi import FastAPI, HTTPException


app = FastAPI(
    title="Distributed IDS Backend",
    version="0.2"
)

DB_MANAGER_URL = "http://localhost:8001"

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

@app.get("/network_events")
def retrieve_networkevents():
    response = requests.get(
        f"{DB_MANAGER_URL}/network_events",
        timeout=5
    )

    response.raise_for_status()

    return response.json()

@app.get("/detections")
def retrieve_detections():
    response = requests.get(
        f"{DB_MANAGER_URL}/detections",
        timeout=5
    )
    
    response.raise_for_status()
    
    return response.json()


@app.get("/alerts")
def retrieve_alerts():
    response = requests.get(
        f"{DB_MANAGER_URL}/detections",
        timeout=5
    )
        
    response.raise_for_status()
        
    return response.json()