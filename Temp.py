import json
import redis

client = redis.Redis(host="localhost", port=6379, decode_responses=True)

event = {
    "event_id": "evt0000001",
    "event_timestamp": "2026-11-03T15:00:00Z",
    "features": {"src_port": 443, "protocol": "TCP"},
}

client.publish("db-events", json.dumps(event))