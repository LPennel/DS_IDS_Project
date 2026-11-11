## Owner: Anthony Taayang (Alert Service)
## Subscribes to detection.results and publishes security.alerts
## only when the ML prediction is ATTACK.

import json
from datetime import datetime

import redis


# Redis configuration
REDIS_HOST = "localhost"
REDIS_PORT = 6379

INPUT_CHANNEL = "detection.results"
OUTPUT_CHANNEL = "security.alerts"

# Fields required by Redis_Message_Contracts.txt (detection.results)
REQUIRED_FIELDS = ("event_id", "prediction", "confidence", "timestamp")


# Connect to Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)

redis_client.ping()

print("Connected to Redis.")


# Subscribe to ML detection results
pubsub = redis_client.pubsub()
pubsub.subscribe(INPUT_CHANNEL)

print(f"Alert Service listening on '{INPUT_CHANNEL}'...")
print(f"Alerts will be published to '{OUTPUT_CHANNEL}'.")
print("Press Ctrl+C to stop.")


def build_alert(detection):
    # security.alerts uses the same four fields as detection.results.
    # event_id, prediction and confidence are copied unchanged so the
    # alert can be traced back to the same NETWORK_EVENT and DETECTIONS row.
    # timestamp = time the alert was raised (becomes ALERTS.alert_timestamp).
    return {
        "event_id": detection["event_id"],
        "prediction": detection["prediction"],
        "confidence": detection["confidence"],
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }


for message in pubsub.listen():

    if message["type"] != "message":
        continue

    try:
        detection = json.loads(message["data"])

        missing = [
            name for name in REQUIRED_FIELDS
            if name not in detection
        ]

        if missing:
            raise ValueError(
                f"detection.results message missing fields: {missing}"
            )

        event_id = detection["event_id"]
        prediction = detection["prediction"]

        # Business rule: alert only when prediction = ATTACK
        if prediction != "ATTACK":
            print()
            print("NO ALERT")
            print("--------")
            print(f"Event: {event_id}")
            print(f"Prediction: {prediction}")
            continue

        alert = build_alert(detection)

        receivers = redis_client.publish(
            OUTPUT_CHANNEL,
            json.dumps(alert)
        )

        print()
        print("SECURITY ALERT RAISED")
        print("---------------------")
        print(f"Event: {event_id}")
        print(f"Prediction: {alert['prediction']}")
        print(f"Confidence: {alert['confidence']}")
        print(f"Published to: {OUTPUT_CHANNEL}")
        print(f"Subscribers that received it: {receivers}")

        if receivers == 0:
            print(
                "WARNING: no subscriber on security.alerts. "
                "Is DB Manager running? This alert will not be stored."
            )

    except Exception as exc:
        print()
        print("ALERT SERVICE ERROR")
        print("-------------------")
        print(exc)
