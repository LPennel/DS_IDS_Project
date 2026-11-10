## REDIS Message storage in MySQL Database
## Authors: Saif and Lawson

import json
from datetime import datetime

import redis
from sqlalchemy.orm import sessionmaker

from SQLAlchemy_IDS_ConnectMySQL import engine
from SQLAlchemy_IDS_CreateTables import NetworkEvent, Detections, Alerts


REDIS_HOST = "localhost"
REDIS_PORT = 6379

NETWORK_CHANNEL = "network.events"
DETECTION_CHANNEL = "detection.results"
ALERT_CHANNEL = "security.alerts"


# Create database session factory
Session = sessionmaker(bind=engine)


# Connect to Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)

redis_client.ping()

print("Connected to Redis.")
print("Connected to MySQL through SQLAlchemy.")


# Subscribe to both channels
pubsub = redis_client.pubsub()
pubsub.subscribe(
    NETWORK_CHANNEL,
    DETECTION_CHANNEL,
    ALERT_CHANNEL
)

print("DB Manager listening on:")
print(f"- {NETWORK_CHANNEL}")
print(f"- {DETECTION_CHANNEL}")
print(f"- {ALERT_CHANNEL}")
print("Press Ctrl+C to stop.")


def parse_timestamp(value):
    return datetime.fromisoformat(value)


def save_network_event(data):
    session = Session()

    try:
        event_id = data["event_id"]

        existing = (
            session.query(NetworkEvent)
            .filter(NetworkEvent.event_id == event_id)
            .first()
        )

        if existing:
            existing.event_timestamp = parse_timestamp(
                data["timestamp"]
            )
            existing.received_at = datetime.now()
            existing.features = data["features"]

            action = "UPDATED"

        else:
            record = NetworkEvent(
                event_id=event_id,
                event_timestamp=parse_timestamp(
                    data["timestamp"]
                ),
                received_at=datetime.now(),
                features=data["features"]
            )

            session.add(record)

            action = "INSERTED"

        session.commit()

        print()
        print("NETWORK EVENT STORED")
        print("--------------------")
        print(f"Event: {event_id}")
        print(f"Action: {action}")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def save_detection(data):
    session = Session()

    try:
        event_id = data["event_id"]

        existing = (
            session.query(Detections)
            .filter(Detections.event_id == event_id)
            .first()
        )

        if existing:
            existing.prediction = data["prediction"]
            existing.confidence = data["confidence"]
            existing.detection_timestamp = parse_timestamp(
                data["timestamp"]
            )
            existing.received_at = datetime.now()

            action = "UPDATED"

        else:
            detection_id = f"D-{event_id[-3:]}"

            record = Detections(
                detection_id=detection_id,
                event_id=event_id,
                prediction=data["prediction"],
                confidence=data["confidence"],
                detection_timestamp=parse_timestamp(
                    data["timestamp"]
                ),
                received_at=datetime.now()
            )

            session.add(record)

            action = "INSERTED"

        session.commit()

        print()
        print("DETECTION STORED")
        print("----------------")
        print(f"Event: {event_id}")
        print(f"Prediction: {data['prediction']}")
        print(f"Confidence: {data['confidence']}")
        print(f"Action: {action}")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def save_alerts(data):
    session = Session()

    try:
        event_id = data["event_id"]

        existing = (
            session.query(Alerts)
            .filter(Alerts.event_id == event_id)
            .first()
        )

        if existing:
            existing.prediction = data["prediction"]
            existing.confidence = data["confidence"]
            existing.alert_timestamp = parse_timestamp(
                data["timestamp"]
            )
            existing.received_at = datetime.now()

            action = "UPDATED"

        else:
            alert_id = f"A-{event_id[-3:]}"

            record = Alerts(
                alert_id=alert_id,
                event_id=event_id,
                prediction=data["prediction"],
                confidence=data["confidence"],
                alert_timestamp=parse_timestamp(
                    data["timestamp"]
                ),
                received_at=datetime.now()
            )

            session.add(record)

            action = "INSERTED"

        session.commit()

        print()
        print("12")
        print("ALERT STORED")
        print("----------------")
        print(f"Event: {event_id}")
        print(f"Prediction: {data['prediction']}")
        print(f"Confidence: {data['confidence']}")
        print(f"Action: {action}")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


for message in pubsub.listen():

    if message["type"] != "message":
        continue

    channel = message["channel"]

    try:
        data = json.loads(message["data"])

        if channel == NETWORK_CHANNEL:
            save_network_event(data)
        elif channel == DETECTION_CHANNEL:
            save_detection(data)
        elif channel == ALERT_CHANNEL:
            save_alerts(data)

    except Exception as exc:
        print()
        print("DB MANAGER ERROR")
        print("----------------")
        print(f"Channel: {channel}")
        print(exc)