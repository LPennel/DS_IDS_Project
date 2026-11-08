# Distributed IDS
## Current Deliverables and Planner Status

**Status date:** 2026-11-03

---

# 1. Current milestone

The team has completed the core distributed detection path:

```text
Backend -> Redis -> ML -> Redis -> DB Manager -> MySQL
```

The next phase should extend this working baseline rather than redesign it.

---

# 2. Planner tasks that can be marked COMPLETED

## Bucket: 01 - Planning & Design

### Approve project architecture and scope
**Status:** Completed  
**Owner:** Team

### Create shared OneDrive repository structure
**Status:** Completed  
**Owner:** Saif

### Define Redis message contracts
**Status:** Completed  
**Owner:** Saif / Team

Current channels:

```text
network.events
detection.results
security.alerts   (planned next)
```

---

## Bucket: 02 - Component Foundations

### Prepare MVP UNSW-NB15 datasets
**Status:** Completed  
**Owner:** Saif

### Configure Docker and Redis locally
**Status:** Completed  
**Owner:** Saif

### Complete Redis Pub/Sub smoke test
**Status:** Completed  
**Owner:** Saif

### Train MVP Random Forest model
**Status:** Completed  
**Owner:** Anthony

Evidence:
- `ids_model.joblib`
- model metrics
- confusion matrix
- sample predictions
- pinned requirements

### Build MySQL / SQLAlchemy foundation
**Status:** Completed  
**Owner:** Lawson

Evidence:
- schema
- ERD
- table creation
- CRUD/query test

### Build FastAPI Backend foundation
**Status:** Completed  
**Owner:** Saif

Evidence:
- `/health`
- `/simulate`
- Redis publishing

---

## Bucket: 03 - Core Integration

### Reproduce MySQL / DB foundation on integration machine
**Status:** Completed  
**Owner:** Saif + Lawson

Proven:
- MySQL running
- `ds_ids_project` created
- four tables created
- SQLAlchemy connection works
- DB test passes

### Reproduce ML model on integration machine
**Status:** Completed  
**Owner:** Saif + Anthony

Proven:
- model loads locally
- 12 expected features
- `EVT-002 -> ATTACK / 1.0`

### Build initial ML Redis integration service
**Status:** Completed for baseline integration  
**Owner:** Saif implementation / Anthony component ownership

File:

```text
04_ML_Model\src\ml_service.py
```

Proven:
- subscribes `network.events`
- runs model
- publishes `detection.results`

### Build initial DB Manager Redis subscriber
**Status:** Completed for baseline integration  
**Owner:** Saif implementation / Lawson component ownership

File:

```text
06_DB_Manager\src\db_manager_service.py
```

Proven:
- subscribes `network.events`
- subscribes `detection.results`
- persists both through SQLAlchemy

### Run first complete core detection pipeline
**Status:** Completed  
**Owner:** Team

Pass:
- 5 network events persisted
- 5 detections persisted

### Trace EVT-002 end-to-end
**Status:** Completed  
**Owner:** Team

Proven:
- same `event_id` preserved
- prediction = ATTACK
- confidence = 1.0

---

# 3. Tasks Saif should put IN PROGRESS now

## Preserve and document core integration baseline
**Bucket:** 03 - Core Integration  
**Owner:** Saif  
**Status:** In Progress  
**Priority:** Important

Checklist:
- save integration screenshots
- save reproducibility guide
- save runbook
- save PASS record
- verify OneDrive paths
- update Planner

## Normalize integration requirements and READMEs
**Bucket:** 03 - Core Integration  
**Owner:** Saif  
**Status:** In Progress  
**Priority:** Important

Checklist:
- ML runtime includes Redis dependency
- DB Manager runtime includes Redis dependency
- DB README explains `DB_PASSWORD`
- Backend README remains current
- each service has one exact startup command

## Coordinate next integration sprint
**Bucket:** 04 - Remaining MVP  
**Owner:** Saif  
**Status:** In Progress  
**Priority:** Important

Checklist:
- Anthony reviews ML integration wrapper
- Lawson reviews DB integration wrapper
- freeze current message contracts before adding features
- assign Alert Service
- assign `security.alerts` persistence

---

# 4. Anthony - immediate focus

## Review and finalize ML integration service
**Bucket:** 03 - Core Integration  
**Owner:** Anthony  
**Status:** In Progress  
**Priority:** Important

Expected work:
- review `04_ML_Model\src\ml_service.py`
- confirm prediction logic
- confirm confidence definition
- confirm exact 12-feature ordering
- add `redis==8.1.0` to runtime requirements
- update ML README with exact startup command

Definition of done:
- another teammate can start ML Service from README
- ML receives `network.events`
- ML publishes valid `detection.results`

Do not retrain unless a specific model defect is found.

## Build Alert Service
**Bucket:** 04 - Remaining MVP  
**Owner:** Anthony  
**Status:** Not Started until integration-wrapper review is complete  
**Priority:** Important

Target:

```text
SUB detection.results
if ATTACK -> PUB security.alerts
```

---

# 5. Lawson - immediate focus

## Review and finalize DB Manager integration service
**Bucket:** 03 - Core Integration  
**Owner:** Lawson  
**Status:** In Progress  
**Priority:** Important

Expected work:
- review `06_DB_Manager\src\db_manager_service.py`
- confirm `NETWORK_EVENT` mapping
- confirm `DETECTIONS` mapping
- confirm dual timestamps
- confirm repeat-run insert/update behavior
- confirm `DB_PASSWORD` approach
- add `redis==8.1.0` to requirements
- update DB Manager README with exact startup command

Definition of done:
- teammate can reproduce DB setup
- subscriber starts with one documented command
- `network.events` persists
- `detection.results` persists

## Build `security.alerts` persistence
**Bucket:** 04 - Remaining MVP  
**Owner:** Lawson  
**Status:** Not Started until current integration-wrapper review is complete  
**Priority:** Important

Target:

```text
SUB security.alerts
-> ALERTS table
```

## Build DB Manager REST read API
**Bucket:** 04 - Remaining MVP  
**Owner:** Lawson  
**Status:** Not Started  
**Priority:** Important

Purpose:

```text
Backend -> REST -> DB Manager -> MySQL
```

Backend should not query MySQL directly.

---

# 6. Next shared integration work

After Anthony and Lawson review their current wrappers:

1. Build Alert Service - Anthony
2. Persist `security.alerts` - Lawson
3. Build DB Manager REST reads - Lawson
4. Connect Backend to DB Manager REST - Saif
5. Implement Circuit Breaker - Saif
6. Implement JWT authentication - Saif
7. Build React dashboard - Saif
8. Full alert-path integration - Team

---

# 7. Do NOT mark these complete yet

- Alert Service
- `security.alerts` flow
- `ALERTS` persistence through Pub/Sub
- DB Manager REST read API
- Backend -> DB Manager REST integration
- Circuit Breaker
- JWT authentication
- React dashboard
- Docker Compose
- final full-system application
- final presentation
- final submission package

---

# 8. Current authoritative integration files

```text
04_ML_Model\src\ml_service.py
05_Backend_API\src\main.py
06_DB_Manager\src\SQLAlchemy_IDS_ConnectMySQL.py
06_DB_Manager\src\SQLAlchemy_IDS_CreateTables.py
06_DB_Manager\src\db_manager_service.py
```

Team members should review the shared OneDrive copies and avoid maintaining competing local versions.

---

# 9. Evidence to preserve

Recommended location:

```text
10_Testing\Integration_Test_Results\2026-11-03_Core_Integration\
```

Recommended filenames:

```text
2026-11-03_Backend_Simulate_5_Events.png
2026-11-03_ML_Service_5_Detections.png
2026-11-03_Redis_Detection_Results.png
2026-11-03_DB_Manager_5_Detections_Stored.png
2026-11-03_Core_Integration_5_Events_5_Detections.png
2026-11-03_Core_Integration_EVT002_MySQL_Trace.png
CORE_INTEGRATION_TEST_RESULT_2026-11-03.md
```

---

# 10. Suggested meeting routine

At every meeting:

1. Open Planner
2. Review completed work
3. Review in-progress work
4. Demonstrate deliverables for tasks marked complete
5. Review blockers
6. Confirm whether any message/schema contract changed
7. Assign next tasks
8. Confirm owner + due date
9. Update Planner before the meeting ends
