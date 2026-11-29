DISTRIBUTED NETWORK IDS
ALERT SERVICE
=============
Owner: Anthony Taayang
Version: 1.0 (2026-11-28). Standalone test PASS (6 checks); integration test PASS
(2026-11-10, 5 events -> 4 alerts); part of the end-to-end test PASS (2026-11-19).


1. PURPOSE
----------
Turn ML detections into security alerts.
Subscribes to detection.results. For every result where prediction = ATTACK,
publishes one alert to security.alerts. NORMAL results are logged and ignored.
The DB Manager stores each alert in the ALERTS table.

Position in the flow:
  Backend -> network.events -> ML -> detection.results -> Alert Service
          -> security.alerts -> DB Manager -> ALERTS (MySQL)


2. DEPENDENCIES
---------------
Python 3.x, redis==8.1.0 (requirements.txt)
Redis running on localhost:6379 (Docker container ids-redis)
No MySQL, no ML model, no DB_PASSWORD. The Alert Service never talks to MySQL.


3. HOW TO RUN
-------------
One-time setup (from 07_Alert_Service):
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Every start (before the Backend /simulate):
  .\.venv\Scripts\python.exe src\alert_service.py

Expected:
  Connected to Redis.
  Alert Service listening on 'detection.results'...
  Alerts will be published to 'security.alerts'.

Test:
  10_Testing\Alert_Service_Tests\test_alert_service_standalone.py
  (ATTACK forwarded, NORMAL ignored, bad input rejected, service survives bad
  input, contract fields, ISO timestamp)


4. INPUTS
---------
Redis channel detection.results (from the ML Service):
  {"event_id":"EVT-002","prediction":"ATTACK","confidence":1.0,"timestamp":"..."}


5. OUTPUTS
----------
Redis channel security.alerts (to the DB Manager):
  {"event_id":"EVT-002","prediction":"ATTACK","confidence":1.0,"timestamp":"..."}
event_id, prediction and confidence are copied unchanged; timestamp is the time
the alert was raised (stored as ALERTS.alert_timestamp).

Alert rule: alert if and only if prediction == "ATTACK". No confidence threshold
(EVT-005, ATTACK 0.6935, raises an alert). A threshold would be a contract change.

Console: SECURITY ALERT RAISED (with "Subscribers that received it: 1") or NO ALERT.
Error handling: missing field or invalid JSON -> ALERT SERVICE ERROR, message
skipped, service keeps running. No subscriber on security.alerts -> WARNING.


6. KNOWN LIMITATIONS
--------------------
- Redis Pub/Sub is at-most-once. If the DB Manager is down when an alert is
  published, that alert is lost. Start order: DB Manager -> ML -> Alert -> Backend.
- If the Alert Service is down, ATTACK detections are still stored in DETECTIONS
  but no ALERTS row is created.
- Alerts are console and database only (no email, SMS or escalation; out of MVP scope).
- Every ATTACK prediction raises an alert, including the model's false alarms
  (2 of 4 alerts in the demo).
- Single instance. Two instances would publish every alert twice (the DB Manager
  would update, not duplicate, the row; untested).
