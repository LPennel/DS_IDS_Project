import json
import redis

CHANNEL = "network.events"

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

pubsub = redis_client.pubsub()
pubsub.subscribe(CHANNEL)

print(f"Listening for messages on '{CHANNEL}'...")
print("Press Ctrl+C to stop.\n")

try:
    for message in pubsub.listen():
        if message["type"] == "message":
            event = json.loads(message["data"])

            print("EVENT RECEIVED")
            print("------------------------------")
            print(json.dumps(event, indent=2))
            print("------------------------------\n")

except KeyboardInterrupt:
    print("\nSubscriber stopped.")

finally:
    pubsub.close()