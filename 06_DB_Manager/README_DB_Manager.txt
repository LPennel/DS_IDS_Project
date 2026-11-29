DISTRIBUTED NETWORK IDS
DB MANAGER (MySQL, Redis subscriber, REST read API)
===================================================
Owner: Lawson Pennel
Version: 1.0 (2026-11-28). Consolidates the earlier README and the v0.2
security.alerts addition. Draft prepared by Saif; Lawson to review.


1. PURPOSE
----------
The DB Manager is the only component that touches MySQL. It has two processes:
- Subscriber (src\db_manager_service.py): listens to all 3 Redis channels and
  stores every event, detection and alert.
- REST read API (src\main.py, port 8001): serves stored data to the Backend
  through the Repository Pattern (src\db_manager_retrieve.py).


2. DEPENDENCIES
---------------
MySQL Server with a database named ds_ids_project.
Python packages pinned in requirements.txt:
  SQLAlchemy==2.1.6, PyMySQL==1.2.3, redis==8.1.0, fastapi==0.162.4,
  uvicorn==0.54.0, bcrypt==5.0.0
Redis running on localhost:6379 (subscriber only).
Environment variable DB_PASSWORD (MySQL password). Never stored in files.

Files (src):
  SQLAlchemy_IDS_ConnectMySQL.py   engine (reads DB_PASSWORD)
  SQLAlchemy_IDS_CreateTables.py   table models
  db_manager_service.py            Redis subscriber, insert-or-update by event_id
  db_manager_retrieve.py           BaseRepository + one repository per table
  main.py                          REST read API
  create_user.py                   creates a login user with a bcrypt hash
ERD: database_design\IDS_ERD.png


3. HOW TO RUN
-------------
One-time setup (from 06_DB_Manager):
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
  (MySQL: create the database ds_ids_project, then)
  .\.venv\Scripts\python.exe src\SQLAlchemy_IDS_CreateTables.py
  .\.venv\Scripts\python.exe src\create_user.py     (one login user, password 8+ chars)

Set the password in each new PowerShell window:
  $secure = Read-Host "Enter your MySQL root password" -AsSecureString
  $env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password

Subscriber (Tab C, start FIRST):
  .\.venv\Scripts\python.exe src\db_manager_service.py
  Expected: "DB Manager listening on:" network.events, detection.results, security.alerts

REST API (Tab F, from 06_DB_Manager exactly):
  .\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
  Expected: "Uvicorn running on http://127.0.0.1:8001"

Do NOT run tests\SQLAlchemy_IDS_Test.py against the demo database: it re-creates
a "Test" user with a plain-text password.


4. INPUTS
---------
Redis (subscriber):
  network.events     -> NETWORK_EVENT
  detection.results  -> DETECTIONS
  security.alerts    -> ALERTS
REST (API, called only by the Backend):
  GET /health
  GET /network_events, /detections, /alerts
  GET /users/{username}   (internal, for login; 404 if unknown)
Contract: 02_Requirements_and_Design\Interface_Contracts\2026-11-13_DB_Manager_REST_Contract_v0.2.md


5. OUTPUTS
----------
MySQL tables (ERD):
  NETWORK_EVENT  event_id (PK), event_timestamp, received_at, features (JSON)
  DETECTIONS     detection_id (PK), event_id (FK, unique), prediction, confidence,
                 detection_timestamp, received_at
  ALERTS         alert_id (PK), event_id (FK, unique), prediction, confidence,
                 alert_timestamp, received_at
  USERS          user_id (PK), user name, bcrypt password hash, created_at
Dual timestamps: *_timestamp is the producer's time, received_at the DB Manager's.

Write rules (subscriber):
- Each save runs in its own SQLAlchemy session: commit on success, rollback on error.
- Insert-or-update by event_id: first run "Action: INSERTED", repeat runs
  "Action: UPDATED". One row per event, never duplicates.
- detection_id = "D-" + last 3 chars of event_id; alert_id = "A-" + last 3 chars.
- Foreign keys hold because one Redis connection receives all 3 channels in
  publish order: event, then detection, then alert.

REST responses:
  {"status":"completed","events":[...]}, {"status":"completed","detections":[...]},
  {"status":"completed","alerts":[...]}, {"status":"completed","user":{...}}

Repository Pattern (db_manager_retrieve.py):
  BaseRepository: get_all(), get_id(record_id) on an injected engine
  NetworkEventsRepository, DetectionsRepository, AlertsRepository: name their table only
  UsersRepository: get_by_username(), maps "User Name"/"Password" to user_name/password_hash

Evidence (10_Testing): DB REST read test 12/12 (2026-11-13, 2026-11-19);
database integrity validation (Integrity-Test-Image1).


6. KNOWN LIMITATIONS
--------------------
- Reads support only "get all" and "get by id"; no filtering, sorting or paging.
- detection_id / alert_id use the last 3 characters of event_id; more than 999
  events, or IDs not in EVT-nnn form, would collide.
- USERS column names ("User Name", "Password") differ from the ERD
  (user_name, password_hash); UsersRepository maps them.
- If the subscriber is down when messages are published, they are lost
  (Redis Pub/Sub keeps no messages).
- One subscriber process; no horizontal scaling.
