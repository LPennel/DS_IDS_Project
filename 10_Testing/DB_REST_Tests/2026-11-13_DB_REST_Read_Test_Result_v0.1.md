# DB Manager REST Read API + Backend Read Routes: Test Result
**Test date:** 2026-11-13 · **Machine:** Saif's integration machine (Windows, OneDrive) · **Run by:** Saif
**Result:** ☑ PASS ☐ FAIL

## Scope
Dashboard read path: **Backend (8000) → REST → DB Manager API (8001) → MySQL**. Locked rule checked: the Backend never queries MySQL directly.

| Component | File | Owner | Reviewer |
|---|---|---|---|
| DB Manager REST API | `06_DB_Manager\src\main.py`, `db_manager_retrieve.py` | Lawson | Saif |
| Backend read routes | `05_Backend_API\src\main.py` (`/network_events`, `/detections`, `/alerts`) | Saif (code written by Lawson) | Saif |
| Contract | `2026-11-11_DB_Manager_REST_Contract` v0.2 (as implemented) | Team | |

## Setup fixes made before testing
- DB Manager `.venv` was missing `fastapi`/`uvicorn`, and the Backend `.venv` was missing `requests`. Both were installed.
- `06_DB_Manager\requirements.txt` was corrected: removed the unused `mysql==0.0.3` and added `redis==8.1.0`. **Lawson to confirm.**

## Results
| # | Test | Expected | Actual |
|---|---|---|---|
| 1 | Package check (both venvs) | imports OK | fastapi 0.162.4, redis 8.1.0, requests 2.34.2 ✅ |
| 2 | DB API standalone (8001), existing 11/10 data | health ok; 5 / 5 / 4; A-001, A-002, A-004, A-005; no EVT-003 | as expected ✅ |
| 3 | Automated test `test_db_rest_read.py` via Backend (existing data) | 12/12 | 12/12 ✅ (14:12:51) |
| 4 | Live run: all 6 services, pre-flight 2 / 2 / 1, `/simulate` at 14:18:28 | fresh alerts readable through Backend | alert_timestamp 14:18:32–34, read via 8000 ✅; test 12/12 ✅ (14:18:43) |
| 5 | Failure baseline: DB API stopped, Backend `/alerts` ×3 | unhandled error (no Circuit Breaker yet) | **HTTP 500 in 4.09 s / 4.22 s / 4.06 s** |
| 5c | Recovery: DB API restarted | `alerts: 4` | `alerts: 4`, `200 OK` ✅ |

## Evidence (`10_Testing\DB_REST_Tests\`)
- `2026-11-13_DB_REST_Read_Test_Output.txt` (auto-generated, live run)
- `2026-11-13_DB_REST_Read_Test.png`
- `2026-11-13_DB_REST_Live_Run.png`
- `2026-11-13_Before_Circuit_Breaker_500.png`

## Before / after for the Circuit Breaker (slide 10)
Test 5 is the **"before"** measurement. Without a breaker:
- every request to a dead DB Manager waits about 4 s (Windows `localhost` tries IPv6, then IPv4)
- every request fails with an unhandled 500

The Circuit Breaker must show the **"after"**:
- after N failures, calls fail immediately with a controlled 503
- after a timeout, one trial call tests recovery

## Open review items (not blocking)
1. **Repository Pattern (locked decision, Lawson):** `db_manager_retrieve.py` is a separate data-access layer, but it is plain functions with raw SQL. Reshape it into one repository class per table before the final demo so the pattern can be defended.
2. **Table-name case:** `SELECT * FROM Detections` works on Windows MySQL but would fail on Linux MySQL (Docker Compose). Use `DETECTIONS`. One-word fix.
3. **Single call point:** the Backend repeats `requests.get` three times. These calls are consolidated into one `db_client.py` function during the Circuit Breaker step.
4. `features` is returned as a JSON string, not an object. The dashboard does not use it.
