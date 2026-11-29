DISTRIBUTED NETWORK IDS
BACKEND / API SERVICE
=====================
Owner: Saif Kidwai
Version: 1.0 (2026-11-28). Replaces README_Backend.txt v0.1,
README_Backend_Circuit_Breaker_addition.txt and README_Backend_JWT_addition.txt
(delete those two files).


1. PURPOSE
----------
The Backend is the single entry point into the system. It:
- signs users in and issues JWT tokens (bcrypt password check)
- publishes simulated network events to Redis (network.events)
- reads events, detections and alerts from the DB Manager REST API and
  returns them to the dashboard
- protects those reads with a Circuit Breaker

The Backend never queries MySQL directly. All data, including the
password hash used at login, comes from the DB Manager over REST.


2. DEPENDENCIES
---------------
Python 3.x, packages pinned in requirements.txt:
  fastapi==0.162.4, uvicorn==0.54.0, redis==8.1.0, requests==2.34.2,
  PyJWT==2.15.1, bcrypt==5.0.0

Services that must already be running:
  Redis (Docker container ids-redis, port 6379)
  DB Manager REST API (port 8001) for login and all reads

Files:
  src\main.py             routes, CORS
  src\auth.py             bcrypt check, JWT create/verify (HS256, 60 min)
  src\db_client.py        the ONLY call point to the DB Manager, wrapped by the breaker
  src\circuit_breaker.py  CLOSED / OPEN / HALF_OPEN state machine (thread-safe)
  ..\03_Data\Demo_Sample\demo_network_events.csv   demo input (first 5 rows)


3. HOW TO RUN
-------------
One-time setup (from 05_Backend_API):
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Every start (from 05_Backend_API, after Redis and the subscribers are running):
  $env:JWT_SECRET = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 48 | ForEach-Object {[char]$_})
  .\.venv\Scripts\python.exe -m uvicorn src.main:app --reload

Expected: "Application startup complete." on http://127.0.0.1:8000

JWT_SECRET is a random value for this session only. It is never stored in
code or files. Without it the Backend refuses to start. Restarting the
Backend creates a new secret, so every user must sign in again.

Full startup order: 09_Integration_and_Deployment\CORE_INTEGRATION_RUNBOOK.md


4. INPUTS (endpoints)
---------------------
Public:
  GET  /health                   -> {"status":"ok","service":"backend-api"}
  GET  /circuit-breaker/status   -> breaker state, failure count, retry time
  POST /auth/login               body {"username","password"} -> access_token

Token required (header  Authorization: Bearer <token>):
  GET  /auth/me                  -> username, user_id
  POST /simulate                 -> publishes 5 demo events
  GET  /network_events           -> via DB Manager
  GET  /detections               -> via DB Manager
  GET  /alerts                   -> via DB Manager

CORS allows only the dashboard: http://localhost:5173 and http://127.0.0.1:5173.


5. OUTPUTS
----------
Redis channel network.events (per Redis_Message_Contracts.txt):
  {"event_id":"EVT-001","timestamp":"2026-11-19T09:41:45","features":{12 values}}

HTTP responses:
  200  data from the DB Manager (status "completed")
  401  no token, invalid or expired token, or wrong username/password
       (same message for unknown user and wrong password)
  503  Redis unavailable (/simulate), or DB Manager unavailable / circuit OPEN

Circuit Breaker (Backend -> DB Manager):
  3 consecutive failures -> OPEN (immediate 503, no network call)
  after 15 s -> HALF_OPEN (one trial call) -> CLOSED on success
  failure = connection error, timeout (5 s) or HTTP 5xx; a 4xx counts as success

Tests and evidence (10_Testing):
  DB_REST_Tests\test_db_rest_read.py            12/12
  Circuit_Breaker_Tests\test_circuit_breaker.py 11/11 (10/10 with login)
  JWT_Tests\test_jwt_auth.py                    14/14


6. KNOWN LIMITATIONS
--------------------
- Circuit Breaker state is in memory per Backend process; a restart resets it to CLOSED.
- No cached fallback on the server; while OPEN the dashboard shows its last data.
- JWT: no refresh tokens, no server-side logout, no roles.
- HTTP on localhost only; HTTPS is needed outside a demo. No login rate limiting.
- /simulate replays a fixed sample of 5 events.
- Redis Pub/Sub is at-most-once: run the pre-flight check (PUBSUB NUMSUB = 2/2/1)
  before /simulate, or events published to a stopped subscriber are lost.
- /health does not reflect the DB Manager; use /circuit-breaker/status.
