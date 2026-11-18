## JWT authentication test: Backend (8000) -> DB Manager API (8001) -> USERS
##
## Needs: DB Manager API on 8001, Backend on 8000 (started with JWT_SECRET set),
## a user created with 06_DB_Manager\src\create_user.py.
## Run with the Backend venv. Asks for the login password (hidden).
## The password is never printed or saved.

import base64
import getpass
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests


BACKEND = "http://127.0.0.1:8000"

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / f"{datetime.now():%Y-%m-%d}_JWT_Auth_Test_Output.txt"
)

lines = []
results = []


def log(text=""):
    print(text)
    lines.append(text)


def check(name, passed, detail=""):
    results.append(passed)
    suffix = f"  ({detail})" if detail else ""
    log(f"  [{'PASS' if passed else 'FAIL'}] {name}{suffix}")


def get(path, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return requests.get(f"{BACKEND}{path}", headers=headers, timeout=10)


def login(username, password):
    return requests.post(
        f"{BACKEND}/auth/login",
        json={"username": username, "password": password},
        timeout=10,
    )


def token_payload(token):
    # Read the claims WITHOUT verifying (only to show exp/iat in the evidence)
    part = token.split(".")[1]
    part += "=" * (-len(part) % 4)
    return json.loads(base64.urlsafe_b64decode(part))


username = os.getenv("IDS_TEST_USERNAME") or input("Login username: ").strip()
password = os.getenv("IDS_TEST_PASSWORD") or getpass.getpass("Login password (hidden): ")

log("JWT AUTHENTICATION TEST")
log("=======================")
log(f"Run at: {datetime.now().isoformat(timespec='seconds')}")
log(f"User:   {username}")

# 1. Public vs protected
log()
log("1. Without a token")
r = get("/health")
check("/health is public", r.status_code == 200, f"HTTP {r.status_code}")
for path in ["/alerts", "/detections", "/network_events", "/auth/me"]:
    r = get(path)
    check(f"GET {path} without token -> 401", r.status_code == 401, f"HTTP {r.status_code}")
r = requests.post(f"{BACKEND}/simulate", timeout=10)
check("POST /simulate without token -> 401", r.status_code == 401, f"HTTP {r.status_code}")

# 2. Bad logins
log()
log("2. Invalid logins")
r = login(username, password + "-wrong")
check("Wrong password -> 401", r.status_code == 401, r.json().get("detail", ""))
r = login("no_such_user_xyz", "whatever123")
check("Unknown user -> 401 (same message)", r.status_code == 401
      and r.json().get("detail") == "Invalid username or password", r.json().get("detail", ""))

# 3. Valid login
log()
log("3. Valid login")
r = login(username, password)
token = r.json().get("access_token") if r.status_code == 200 else None
check("Correct password -> 200 + JWT", r.status_code == 200 and bool(token),
      f"HTTP {r.status_code}, token_type={r.json().get('token_type')}")

if not token:
    log("  Cannot continue without a token (check username/password).")
    results.append(False)
else:
    claims = token_payload(token)
    lifetime = claims["exp"] - claims["iat"]
    check("Token holds user + expiry (60 min)", str(claims.get("sub")).lower() == username.lower() and lifetime == 3600,
          f"sub={claims.get('sub')}, user_id={claims.get('user_id')}, lifetime={lifetime} s")
    log(f"  token (first 20 chars): {token[:20]}...")

    # 4. Protected routes with token
    log()
    log("4. With a valid token")
    r = get("/auth/me", token)
    check("/auth/me returns the logged-in user", r.status_code == 200 and str(r.json().get("username")).lower() == username.lower(),
          str(r.json()))
    r = get("/alerts", token)
    count = len(r.json().get("alerts", [])) if r.status_code == 200 else None
    check("GET /alerts with token -> 200", r.status_code == 200, f"{count} alerts")

    # 5. Forged tokens
    log()
    log("5. Forged / broken tokens")
    head, body, sig = token.split(".")
    tampered = f"{head}.{body}.{'A' if sig[0] != 'A' else 'B'}{sig[1:]}"
    r = get("/alerts", tampered)
    check("Tampered signature -> 401", r.status_code == 401, f"HTTP {r.status_code}")
    r = get("/alerts", "not.a.jwt")
    check("Garbage token -> 401", r.status_code == 401, f"HTTP {r.status_code}")

overall = all(results)
log()
log(f"RESULT: {'PASS' if overall else 'FAIL'} ({sum(results)}/{len(results)} checks)")

OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nEvidence saved to: {OUTPUT_FILE}")
sys.exit(0 if overall else 1)
