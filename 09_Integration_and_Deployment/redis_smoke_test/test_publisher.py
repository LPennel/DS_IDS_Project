import json
import redis

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

event = {
    "event_id": "EVT-TEST-001",
    "timestamp": "2026-10-22T12:00:00",
    "features": {
        "sttl": 254,
        "ct_state_ttl": 2,
        "rate": 10.5
    }
}

redis_client.publish(
    "network.events",
    json.dumps(event)
)

print("Test event published to network.events")