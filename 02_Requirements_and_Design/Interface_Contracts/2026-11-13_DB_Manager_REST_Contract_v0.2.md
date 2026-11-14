# DB Manager REST Read API: Interface Contract v0.2 (AS IMPLEMENTED)
**Date:** 2026-11-13 · **Supersedes:** the v0.1 proposal of 2026-11-11
**Provider:** DB Manager API, `06_DB_Manager\src\main.py` + `db_manager_retrieve.py` (Lawson), port **8001**
**Consumer:** Backend `05_Backend_API\src\main.py` (Saif), port 8000 → later wrapped by the Circuit Breaker

## DB Manager API (8001)

| Method | Path | Response |
|---|---|---|
| GET | `/health` | `{"status": "ok", "service": "dbmanager-api"}` |
| GET | `/network_events` | `{"status": "completed", "events": [ ... ]}` |
| GET | `/detections` | `{"status": "completed", "detections": [ ... ]}` |
| GET | `/alerts` | `{"status": "completed", "alerts": [ ... ]}` |

All rows are returned, with no limit or ordering. Row fields equal the table columns:
- **events:** `event_id, event_timestamp, received_at, features`. `features` is a JSON **string**.
- **detections:** `detection_id, event_id, prediction, confidence, detection_timestamp, received_at`
- **alerts:** `alert_id, event_id, confidence, prediction, alert_timestamp, received_at`

## Backend pass-through (8000)
`GET /network_events`, `/detections` and `/alerts` call the same path on 8001 and return the body unchanged. The timeout is 5 s.

## Known gaps (accepted for MVP)
- No `/summary` or `/events/{id}`. The dashboard counts from the lists.
- `/health` does not check MySQL.
- DB Manager down → the Backend returns an unhandled 500 after about 4 s. The Circuit Breaker step replaces this with a fast 503 and recovery.

## Changes to this contract
Any change to paths or field names must be agreed by the team first (Working Rule 4).
