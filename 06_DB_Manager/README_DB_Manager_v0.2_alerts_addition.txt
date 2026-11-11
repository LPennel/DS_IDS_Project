
README_DB_Manager - v0.2 addition (2026-11-10): security.alerts persistence
==========================================================================
Owner to review: Lawson Pennel
Append this section to README_DB_Manager.txt after review.

What changed in src\db_manager_service.py
-----------------------------------------
1. New channel constant:      ALERT_CHANNEL = "security.alerts"
2. Import adds Alerts:        from SQLAlchemy_IDS_CreateTables import NetworkEvent, Detections, Alerts
3. Subscribes to 3 channels:  network.events, detection.results, security.alerts
4. New function save_alert(): same insert-or-update pattern as save_detection()
5. Dispatch loop:             elif channel == ALERT_CHANNEL: save_alert(data)

Nothing else changed. The logic of save_network_event() and
save_detection() is unchanged. No schema change: the ALERTS table already
exists in SQLAlchemy_IDS_CreateTables.py.

Mapping: security.alerts -> ALERTS
----------------------------------
alert_id         = "A-" + last 3 chars of event_id  (EVT-002 -> A-002)
event_id         = message event_id (FK to NETWORK_EVENT, UNIQUE)
prediction       = message prediction
confidence       = message confidence
alert_timestamp  = message timestamp (when Alert Service raised it)
received_at      = datetime.now() when DB Manager stored it

Dual timestamps: alert_timestamp is the producer's time and
received_at is the consumer's time. The gap between them shows
end-to-end delivery latency.

Repeat runs
-----------
First run: Action: INSERTED. Repeat runs: Action: UPDATED (one row per event_id).

Expected startup output
-----------------------
Connected to Redis.
Connected to MySQL through SQLAlchemy.
DB Manager listening on:
- network.events
- detection.results
- security.alerts
Press Ctrl+C to stop.

Why the foreign key does not fail
---------------------------------
ALERTS.event_id must already exist in NETWORK_EVENT. DB Manager uses a
single Redis connection for all three channels, and Redis delivers
messages to one connection in the order they were published. The
network.events message for EVT-002 is always published before the ML
result for EVT-002, which is always published before the alert. So
DB Manager always stores the event first.

Known limitations
-----------------
- alert_id uses event_id[-3:], like detection_id. Event IDs that are not
  in EVT-nnn form, or more than 999 events, would collide.
  This is acceptable for the 5-event demo and is the same limitation
  DETECTIONS already has.
- Not yet refactored to the Repository Pattern. That is a separate,
  Lawson-owned task. It is a locked design decision, so it still has to be done.
