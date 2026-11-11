## Standalone test for 07_Alert_Service\src\alert_service.py
##
## Needs ONLY Redis + a running Alert Service.
## Stop ML Service and DB Manager before running this, so the fake
## TST-9xx detections are not sent to MySQL.
##
## Acts as a fake ML Service (publishes detection.results) and a fake
## DB Manager (subscribes security.alerts), then checks what came out.

import json
import sys
import time
from datetime import datetime
from pathlib import Path

import redis


REDIS_HOST = "localhost"
REDIS_PORT = 6379

INPUT_CHANNEL = "detection.results"
OUTPUT_CHANNEL = "security.alerts"

WAIT_SECONDS = 3

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / f"{datetime.now():%Y-%m-%d}_Alert_Standalone_Test_Output.txt"
)

lines = []


def log(text=""):
    print(text)
    lines.append(text)


def now():
    return datetime.now().isoformat(timespec="seconds")


# Test inputs, in publish order
TEST_MESSAGES = [
    ("ATTACK is forwarded",
     json.dumps({"event_id": "TST-901", "prediction": "ATTACK",
                 "confidence": 0.93, "timestamp": now()})),
    ("NORMAL is not forwarded",
     json.dumps({"event_id": "TST-902", "prediction": "NORMAL",
                 "confidence": 0.54, "timestamp": now()})),
    ("Missing field is rejected",
     json.dumps({"event_id": "TST-903", "prediction": "ATTACK",
                 "timestamp": now()})),
    ("Non-JSON is rejected",
     "this is not json"),
    ("Service still alive after bad input",
     json.dumps({"event_id": "TST-905", "prediction": "ATTACK",
                 "confidence": 1.0, "timestamp": now()})),
]

EXPECTED_ALERT_IDS = ["TST-901", "TST-905"]


client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)
client.ping()

log("ALERT SERVICE STANDALONE TEST")
log("=============================")
log(f"Run at: {now()}")

# Pre-check: is the Alert Service subscribed to detection.results?
subscriber_count = dict(client.pubsub_numsub(INPUT_CHANNEL))[INPUT_CHANNEL]
log(f"Subscribers on {INPUT_CHANNEL}: {subscriber_count}")

if subscriber_count == 0:
    log("FAIL: Alert Service is not running. Start alert_service.py first.")
    sys.exit(1)

if subscriber_count > 1:
    log("WARNING: more than one subscriber on detection.results.")
    log("Stop ML-dependent services (DB Manager) for a clean standalone test.")

# Fake DB Manager: listen on security.alerts BEFORE publishing
pubsub = client.pubsub()
pubsub.subscribe(OUTPUT_CHANNEL)
pubsub.get_message(timeout=1)  # consume subscribe confirmation

# Fake ML Service: publish test detections
log()
log("Published to detection.results:")
for label, payload in TEST_MESSAGES:
    client.publish(INPUT_CHANNEL, payload)
    log(f"  {label:<38} {payload[:60]}")

# Collect alerts
received = []
deadline = time.time() + WAIT_SECONDS
while time.time() < deadline:
    message = pubsub.get_message(timeout=0.5)
    if message and message["type"] == "message":
        received.append(json.loads(message["data"]))

log()
log("Received on security.alerts:")
for alert in received:
    log(f"  {json.dumps(alert)}")

# Checks
results = []


def check(name, passed):
    results.append(passed)
    log(f"  [{'PASS' if passed else 'FAIL'}] {name}")


received_ids = [a.get("event_id") for a in received]
by_id = {a.get("event_id"): a for a in received}

log()
log("Checks:")
check("Exactly 2 alerts received (TST-901, TST-905)",
      received_ids == EXPECTED_ALERT_IDS)
check("NORMAL event TST-902 produced no alert",
      "TST-902" not in received_ids)
check("Malformed event TST-903 produced no alert",
      "TST-903" not in received_ids)
check("Alert has exactly the 4 contract fields",
      all(set(a) == {"event_id", "prediction", "confidence", "timestamp"}
          for a in received) and len(received) > 0)
check("event_id / prediction / confidence copied unchanged",
      by_id.get("TST-901", {}).get("prediction") == "ATTACK"
      and by_id.get("TST-901", {}).get("confidence") == 0.93
      and by_id.get("TST-905", {}).get("confidence") == 1.0)


def iso_ok(value):
    try:
        datetime.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


check("Alert timestamp is ISO format (DB Manager can parse it)",
      all(iso_ok(a.get("timestamp")) for a in received)
      and len(received) > 0)

overall = all(results)
log()
log(f"RESULT: {'PASS' if overall else 'FAIL'} "
    f"({sum(results)}/{len(results)} checks)")

OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nEvidence saved to: {OUTPUT_FILE}")

sys.exit(0 if overall else 1)
