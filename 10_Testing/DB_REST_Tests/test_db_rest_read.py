## Test for the DB Manager REST read API (06_DB_Manager, port 8001)
## and the Backend pass-through routes (05_Backend_API, port 8000).
##
## Needs: MySQL holding a completed /simulate run (5 events, 5 detections,
## 4 alerts), DB Manager API on 8001, Backend on 8000.
## Run with the Backend venv (it already has `requests`).
## Since 2026-11-17 (JWT) it logs in first; Backend reads send the token.

import sys
from datetime import datetime
from pathlib import Path

import requests


DB_API = "http://127.0.0.1:8001"
BACKEND = "http://127.0.0.1:8000"
TIMEOUT = 5

# (endpoint path, key that holds the list in the response)
ENDPOINTS = [
    ("/network_events", "events"),
    ("/detections", "detections"),
    ("/alerts", "alerts"),
]

EXPECTED_COUNTS = {"/network_events": 5, "/detections": 5, "/alerts": 4}

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / f"{datetime.now():%Y-%m-%d}_DB_REST_Read_Test_Output.txt"
)

lines = []
results = []


# ---------- Login (JWT) ----------
# Backend routes need a token since 2026-11-17. The password is asked
# hidden (or read from IDS_TEST_USERNAME / IDS_TEST_PASSWORD) and never saved.
import getpass
import os


def get_token():
    username = os.getenv("IDS_TEST_USERNAME") or input("Login username: ").strip()
    password = os.getenv("IDS_TEST_PASSWORD") or getpass.getpass("Login password (hidden): ")
    response = requests.post(
        "http://127.0.0.1:8000/auth/login",
        json={"username": username, "password": password},
        timeout=10,
    )
    if response.status_code != 200:
        print(f"LOGIN FAILED: HTTP {response.status_code} {response.text}")
        sys.exit(1)
    return response.json()["access_token"]


AUTH_HEADERS = {"Authorization": f"Bearer {get_token()}"}


def log(text=""):
    print(text)
    lines.append(text)


def check(name, passed, detail=""):
    results.append(passed)
    suffix = f"  ({detail})" if detail else ""
    log(f"  [{'PASS' if passed else 'FAIL'}] {name}{suffix}")


def get(base, path):
    headers = AUTH_HEADERS if base == BACKEND else {}
    response = requests.get(f"{base}{path}", headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


log("DB MANAGER REST READ API TEST")
log("=============================")
log(f"Run at: {datetime.now().isoformat(timespec='seconds')}")

# 1. Health
log()
log("1. Health")
for name, base, service in [("DB Manager API", DB_API, "dbmanager-api"),
                            ("Backend", BACKEND, "backend-api")]:
    try:
        body = get(base, "/health")
        check(f"{name} /health", body.get("service") == service, str(body))
    except requests.RequestException as exc:
        check(f"{name} /health", False, f"not reachable: {exc}")

if not all(results):
    log()
    log("RESULT: FAIL - start both services first (see runbook).")
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.exit(1)

# 2. Direct reads from DB Manager API
log()
log("2. Direct reads from DB Manager API (8001)")
direct = {}
for path, key in ENDPOINTS:
    body = get(DB_API, path)
    rows = body.get(key, [])
    direct[path] = rows
    check(f"GET {path} returns {EXPECTED_COUNTS[path]} rows",
          len(rows) == EXPECTED_COUNTS[path], f"got {len(rows)}")

# 3. Content checks
log()
log("3. Content checks")
alerts_by_event = {a["event_id"]: a for a in direct["/alerts"]}
detections_by_event = {d["event_id"]: d for d in direct["/detections"]}
event_ids = {e["event_id"] for e in direct["/network_events"]}

evt2 = alerts_by_event.get("EVT-002", {})
check("EVT-002 alert is A-002, ATTACK, confidence 1",
      evt2.get("alert_id") == "A-002"
      and evt2.get("prediction") == "ATTACK"
      and float(evt2.get("confidence", -1)) == 1.0,
      str(evt2) if evt2 else "missing")
check("EVT-003 (NORMAL) has no alert",
      "EVT-003" not in alerts_by_event)
check("Every alert is an ATTACK",
      all(a["prediction"] == "ATTACK" for a in direct["/alerts"]))
check("Every alert traces to a detection and an event (same event_id)",
      all(e in detections_by_event and e in event_ids
          for e in alerts_by_event))

# 4. Backend pass-through returns the same data
log()
log("4. Backend pass-through (8000 -> 8001)")
for path, key in ENDPOINTS:
    body = get(BACKEND, path)
    check(f"Backend GET {path} matches DB Manager API",
          body.get(key) == direct[path],
          f"{len(body.get(key, []))} rows")

overall = all(results)
log()
log(f"RESULT: {'PASS' if overall else 'FAIL'} "
    f"({sum(results)}/{len(results)} checks)")

OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nEvidence saved to: {OUTPUT_FILE}")

sys.exit(0 if overall else 1)
