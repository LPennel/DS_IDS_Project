
Alert Service
=============
Owner: Anthony Taayang
Status: v0.1 (2026-11-10) - standalone test PASS, integration test pending on team machine

Purpose
-------
Turn ML detections into security alerts.

Subscribes to detection.results. For every message where
prediction = ATTACK, publishes one alert to security.alerts.
NORMAL results are logged and ignored. DB Manager stores the
alert in the ALERTS table.

Position in the flow
--------------------
Backend -> network.events -> ML -> detection.results -> Alert Service
        -> security.alerts -> DB Manager -> ALERTS (MySQL)

Dependencies
------------
Python 3.x
redis==8.1.0          (requirements.txt)
Redis running on localhost:6379 (Docker container ids-redis)

No MySQL, no ML model, no DB_PASSWORD needed. The Alert Service
never talks to MySQL directly.

How to run
----------
One-time setup:

  cd "$env:OneDrive\Distributed_Network_IDS_Project\07_Alert_Service"
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Start (every time, BEFORE /simulate):

  cd "$env:OneDrive\Distributed_Network_IDS_Project\07_Alert_Service"
  .\.venv\Scripts\python.exe src\alert_service.py

Expected:

  Connected to Redis.
  Alert Service listening on 'detection.results'...
  Alerts will be published to 'security.alerts'.
  Press Ctrl+C to stop.

Input (detection.results, from ML Service)
------------------------------------------
{"event_id": "EVT-002", "prediction": "ATTACK",
 "confidence": 1.0, "timestamp": "2026-11-10T15:43:56"}

Output (security.alerts, to DB Manager)
---------------------------------------
{"event_id": "EVT-002", "prediction": "ATTACK",
 "confidence": 1.0, "timestamp": "2026-11-10T15:43:57"}

event_id, prediction and confidence are copied unchanged.
timestamp is the time the alert was raised (stored as
ALERTS.alert_timestamp). Fields follow Redis_Message_Contracts.txt v0.1.

Alert rule
----------
Alert if and only if prediction == "ATTACK".
There is no confidence threshold. EVT-005 (ATTACK, 0.6935) raises
an alert. Adding a threshold would be a contract/requirement change.

Error handling
--------------
- Missing field or invalid JSON: prints ALERT SERVICE ERROR, skips
  the message, keeps running.
- No subscriber on security.alerts: prints a WARNING. The alert is
  NOT stored, because Redis Pub/Sub does not keep messages.

Test
----
10_Testing\Alert_Service_Tests\test_alert_service_standalone.py
(6 checks: ATTACK forwarded, NORMAL ignored, bad input rejected,
service survives bad input, contract fields, ISO timestamp)

Known limitations
-----------------
- Redis Pub/Sub is fire-and-forget (at-most-once). If DB Manager is
  down when an alert is published, that alert is lost. Start order
  matters: DB Manager -> ML -> Alert Service -> Backend /simulate.
- If the Alert Service is down, ATTACK detections are still stored in
  DETECTIONS, but no ALERTS row is created for them.
- Alerts are console + database only. No email/SMS/escalation (out of
  MVP scope per Working_Rules.txt).
- Single instance. Running two Alert Services would publish every
  alert twice. DB Manager would UPDATE, not duplicate, the row, but
  this is untested.
