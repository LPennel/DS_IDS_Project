import csv
import json
from datetime import datetime
from pathlib import Path
import sys

import redis
from fastapi import FastAPI, HTTPException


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

DATA_RETRIEVER = str(
    PROJECT_ROOT
    / "06_DB_Manager"
    /"src"
)

sys.path.insert(0,str(DATA_RETRIEVER))
import db_manager_retrieve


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
    networkevents = db_manager_retrieve.get_networkevents()

    formatted_networkevents = []

    for event in networkevents:
        formatted_networkevents.append(
                { "event_id": event[0], 
                "event_timestamp": event[1]}
                )
    print(formatted_networkevents)

    return{
        "status": "completed",
        "detections": formatted_networkevents
    }

@app.get("/detections")
def retrieve_detections():
    detections = db_manager_retrieve.get_detections()

    formatted_detections = []

    for det in detections:
        formatted_detections.append(
                {"detection_id": det[0], 
                "event_id": det[1], 
                "prediction": det[2], 
                "confidence": det[3], 
                "detection_timestamp": det[4]}
                )
    print(formatted_detections)

    return{
        "status": "completed",
        "detections": formatted_detections
    }

@app.get("/alerts")
def retrieve_alerts():
    alerts = db_manager_retrieve.get_alerts()

    formatted_alerts = []

    for alert in alerts:
        formatted_alerts.append(
                {"alert_id": alert[0], 
                "event_id": alert[1], 
                "prediction": alert[2], 
                "confidence": alert[3], 
                "detection_timestamp": alert[4]}
                )
    print(formatted_alerts)

    return{
        "status": "completed",
        "detections": formatted_alerts
    }