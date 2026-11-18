## Guided Circuit Breaker test: Backend (8000) -> DB Manager API (8001)
##
## Needs: Backend on 8000 (with circuit_breaker.py), DB Manager API on 8001,
## MySQL with data. Run with the Backend venv.
## Since 2026-11-17 (JWT) it logs in first (while the DB Manager API is up).
## The script tells you when to STOP and when to RESTART the DB Manager API
## (Tab F), and waits until it sees that you did it.

import sys
import time
from datetime import datetime
from pathlib import Path

import requests


BACKEND = "http://127.0.0.1:8000"
DB_API = "http://127.0.0.1:8001"
READ_PATH = "/alerts"

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / f"{datetime.now():%Y-%m-%d}_Circuit_Breaker_Test_Output.txt"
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


def state():
    return requests.get(f"{BACKEND}/circuit-breaker/status", timeout=5).json()


def timed_read(label):
    start = time.perf_counter()
    response = requests.get(f"{BACKEND}{READ_PATH}", headers=AUTH_HEADERS, timeout=30)
    seconds = round(time.perf_counter() - start, 2)
    try:
        detail = response.json().get("detail", "")
    except ValueError:
        detail = ""
    circuit = state()["state"]
    log(f"  {label:<26} HTTP {response.status_code}  {seconds:>5} s  "
        f"circuit={circuit:<9} {detail}")
    return response.status_code, seconds, circuit


def db_api_up():
    try:
        return requests.get(f"{DB_API}/health", timeout=2).ok
    except requests.RequestException:
        return False


def wait_for(condition, description, limit=120):
    print(f"  ...waiting for: {description}")
    deadline = time.time() + limit
    while time.time() < deadline:
        if condition():
            return True
        time.sleep(1)
    return False


def finish():
    overall = all(results)
    log()
    log(f"RESULT: {'PASS' if overall else 'FAIL'} "
        f"({sum(results)}/{len(results)} checks)")
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nEvidence saved to: {OUTPUT_FILE}")
    sys.exit(0 if overall else 1)


log("CIRCUIT BREAKER TEST (Backend -> DB Manager REST)")
log("==================================================")
log(f"Run at: {datetime.now().isoformat(timespec='seconds')}")

# ---------- Phase 1: healthy ----------
log()
log("Phase 1: DB Manager API up")
try:
    s = state()
except requests.RequestException as exc:
    log(f"  Backend not reachable: {exc}")
    results.append(False)
    finish()

log(f"  breaker settings: threshold={s['failure_threshold']} failures, "
    f"recovery={s['recovery_timeout_seconds']} s")
code, _, circuit = timed_read("normal read")
check("Normal read works, circuit CLOSED", code == 200 and circuit == "CLOSED")

# ---------- Phase 2: DB API down ----------
log()
input(">>> Now STOP the DB Manager API (Tab F: press Ctrl+C and leave it stopped), then press Enter here... ")
if not wait_for(lambda: not db_api_up(), "DB Manager API to stop"):
    log("  DB Manager API is still running. Stop it and run the test again.")
    results.append(False)
    finish()

log("Phase 2: DB Manager API down")
threshold = s["failure_threshold"]
slow_times = []
for n in range(1, threshold + 1):
    code, secs, circuit = timed_read(f"failing call {n}")
    slow_times.append(secs)
    if code == 200:
        log("  STOPPED: the DB Manager API answered again, so it was restarted too early.")
        log("  Keep Tab F stopped until the test asks you to RESTART it, then run the test again.")
        results.append(False)
        finish()
    if n < threshold:
        check(f"Call {n}: controlled 503, circuit still CLOSED",
              code == 503 and circuit == "CLOSED")
    else:
        check(f"Call {n}: controlled 503, circuit now OPEN",
              code == 503 and circuit == "OPEN")

fast_times = []
for n in range(1, 4):
    code, secs, circuit = timed_read(f"fast-fail call {n}")
    fast_times.append(secs)
    check(f"Fast-fail call {n}: 503 while OPEN", code == 503 and circuit == "OPEN")

check("Fast-fail calls answer in under 0.5 s (no network wait)",
      max(fast_times) < 0.5,
      f"real ~{round(sum(slow_times)/len(slow_times), 2)} s vs "
      f"fast ~{round(sum(fast_times)/len(fast_times), 3)} s")

# ---------- Phase 3: recovery ----------
log()
input(">>> Now RESTART the DB Manager API (Tab F: press Up arrow, then Enter), then press Enter here... ")
if not wait_for(db_api_up, "DB Manager API to start"):
    log("  DB Manager API did not come back. Start it and run the test again.")
    results.append(False)
    finish()

log("Phase 3: DB Manager API back up")
s = state()
if s["state"] == "OPEN" and s["retry_in_seconds"]:
    code, _, circuit = timed_read("read before timeout")
    check("Still fast-fails until the recovery timeout passes",
          code == 503 and circuit == "OPEN")
    s = state()
    wait = (s["retry_in_seconds"] or 0) + 1
    log(f"  waiting {wait} s for the recovery timeout...")
    time.sleep(wait)

code, _, circuit = timed_read("trial call (HALF_OPEN)")
check("Trial call succeeds and circuit CLOSES", code == 200 and circuit == "CLOSED")

code, _, circuit = timed_read("normal read")
check("Normal reads work again", code == 200 and circuit == "CLOSED")

finish()
