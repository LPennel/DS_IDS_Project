# Core Integration Test Result
## 2026-11-03

**Project:** CS512A Distributed Network Intrusion Detection and Alerting System  
**Test type:** Core distributed integration baseline  
**Result:** PASS

---

# Objective

Verify the working flow:

```text
FastAPI Backend
      |
      v
Redis network.events
      |--------------------> DB Manager
      v
ML Detection Service
      |
      v
Redis detection.results
      |
      v
DB Manager
      |
      v
MySQL
```

---

# Test input

Five demo events:

```text
EVT-001
EVT-002
EVT-003
EVT-004
EVT-005
```

Source:

```text
03_Data\Demo_Sample\demo_network_events.csv
```

---

# Backend result

`POST /simulate` returned:

```text
status          completed
channel         network.events
published_count 5
```

Result: PASS.

---

# ML result

```text
EVT-001  ATTACK  0.8200
EVT-002  ATTACK  1.0000
EVT-003  NORMAL  0.5400
EVT-004  ATTACK  1.0000
EVT-005  ATTACK  0.6935
```

All five results were published to `detection.results`.

Result: PASS.

---

# DB Manager result

All five original events were persisted into `NETWORK_EVENT`.

All five detection results were persisted into `DETECTIONS`.

Result: PASS.

---

# Direct MySQL verification

```text
network_event_count = 5
detection_count = 5
```

Rows:

```text
EVT-001  ATTACK  0.82
EVT-002  ATTACK  1
EVT-003  NORMAL  0.54
EVT-004  ATTACK  1
EVT-005  ATTACK  0.6935
```

Result: PASS.

---

# EVT-002 trace

`EVT-002` exists in:

- `NETWORK_EVENT`
- `DETECTIONS`

Result:

```text
prediction = ATTACK
confidence = 1
```

Same `event_id` preserved across the services.

Result: PASS.

---

# Dual timestamp behavior

Database records preserve:

- event/detection timestamp from the message
- `received_at` timestamp recorded by DB Manager

During local tests these may be identical to the second because processing completes very quickly.

Result: PASS.

---

# Integration issue discovered and resolved

Initial detection persistence failed with:

```text
'model_version' is an invalid keyword argument for Detections
```

Cause:

The DB Manager integration wrapper attempted to write `model_version`, while Lawson's final `Detections` SQLAlchemy model did not expose that field.

Resolution:

`model_version` was removed from `db_manager_service.py` because it is not required for the current MVP.

After correction, all five detection records persisted successfully.

---

# Final result

**PASS**

The team has a working core distributed detection pipeline:

```text
Backend -> Redis -> ML -> Redis -> DB Manager -> MySQL
```

The next functional milestone is:

```text
detection.results
      |
      v
Alert Service
      |
      | if ATTACK
      v
security.alerts
      |
      v
DB Manager
      |
      v
ALERTS
```
