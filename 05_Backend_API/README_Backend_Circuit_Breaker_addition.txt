
README_Backend - addition (2026-11-13): Circuit Breaker
=======================================================
Owner: Saif Kidwai
Append this section to README_Backend.txt.

Purpose
-------
Protect the Backend when the DB Manager REST API (port 8001) is down or
failing. Instead of every dashboard request waiting ~4 s and crashing with
HTTP 500, the Backend fails fast with a controlled HTTP 503 and checks for
recovery automatically. (Approved design, slide 10: Failure Handling.)

Files
-----
src/circuit_breaker.py   CircuitBreaker class (CLOSED / OPEN / HALF_OPEN), thread-safe
src/db_client.py         get_from_db_manager(): the single Backend -> DB Manager call point,
                         wrapped by the breaker
src/main.py              read routes call db_client. New route: GET /circuit-breaker/status

Settings (src/db_client.py)
---------------------------
failure_threshold = 3     consecutive failures before the circuit OPENS
recovery_timeout  = 15 s  time OPEN before one trial call is allowed
TIMEOUT_SECONDS   = 5     per-request timeout to the DB Manager
DB_MANAGER_URL    = http://127.0.0.1:8001  (not "localhost": on Windows it tries IPv6 first and
                          adds ~2 s to every call; measured 2.02 s -> 0.02 s per read)

What counts as a failure: connection refused, timeout, or HTTP 5xx from the DB Manager.
HTTP 2xx/4xx count as success (the service answered).

Behaviour
---------
CLOSED     calls go through. 3 failures in a row -> OPEN
OPEN       calls rejected immediately: 503 "DB Manager unavailable (circuit OPEN, retry in N s)"
HALF_OPEN  after 15 s, ONE trial call goes through. Success -> CLOSED; failure -> OPEN again
State changes are printed in the Backend console, e.g.
  CIRCUIT BREAKER [db-manager]: CLOSED -> OPEN

How to run
----------
No new packages. Start the Backend as before:
  .\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
Check the state:
  Invoke-RestMethod http://127.0.0.1:8000/circuit-breaker/status

Test
----
10_Testing\Circuit_Breaker_Tests\test_circuit_breaker.py (guided: it tells you when to
stop and restart the DB Manager API).

Where and why (for the report)
------------------------------
WHERE: only on the synchronous REST call Backend -> DB Manager API. This is the one
       place where a request waits on another service.
WHY:   without it, a dead DB Manager makes every dashboard request hang (~4 s measured with localhost)
       and fail with 500, tying up Backend worker threads. With it, after 3 failures the
       Backend stops calling, answers instantly with a clear 503, and probes for recovery
       with a single request instead of a flood.
NOT used on Redis Pub/Sub: publishing is fire-and-forget and does not wait on a consumer.
Thread-safe (lock) because FastAPI runs sync routes in a thread pool, so concurrent
dashboard requests share one breaker. Tested: 50 concurrent requests -> exactly 1 trial call.

Known limitations
-----------------
- State is in memory, per Backend process. Restarting the Backend resets it to CLOSED.
- The Backend's own /health does not depend on the DB Manager. Use /circuit-breaker/status.
- No cached fallback data. While OPEN the dashboard shows "unavailable", not stale data.
