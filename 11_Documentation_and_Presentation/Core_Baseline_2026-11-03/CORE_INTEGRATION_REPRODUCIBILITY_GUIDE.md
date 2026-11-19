# Distributed Network Intrusion Detection and Alerting System
## Core Integration Reproducibility Guide

**Project:** CS512A Distributed Network Intrusion Detection and Alerting System  
**Baseline date:** 2026-11-03 · **Updated:** 2026-11-19 (React dashboard; earlier: JWT, REST read API, Circuit Breaker)  
**Purpose:** Allow another team member to reproduce the working core integration on a Windows machine.

---

# 1. What this baseline proves

The following distributed workflow has been successfully demonstrated:

```text
FastAPI Backend
      |
      | publish: network.events
      v
Redis Pub/Sub
      |-------------------------> DB Manager -> NETWORK_EVENT
      v
ML Detection Service
      |
      | publish: detection.results
      v
Redis Pub/Sub
      |-------------------------> DB Manager -> DETECTIONS
      v
Alert Service (only if prediction = ATTACK)
      |
      | publish: security.alerts
      v
Redis Pub/Sub
      |
      v
DB Manager -> ALERTS -> MySQL
                              |
Backend (8000) --REST + Circuit Breaker--> DB Manager REST API (8001) --> MySQL   (reads)
React dashboard (5173) --JWT--> Backend (8000)   (all routes except /health need a token)
```

Five demo events (`EVT-001` through `EVT-005`) were published, classified, persisted, and alerted on.

Successful direct MySQL verification (2026-11-10):

```text
network_event_count = 5
detection_count     = 5
alert_count         = 4
```

Known-good output:

```text
EVT-001  ATTACK  0.82    A-001
EVT-002  ATTACK  1.00    A-002
EVT-003  NORMAL  0.54    (no alert)
EVT-004  ATTACK  1.00    A-004
EVT-005  ATTACK  0.6935  A-005
```

`EVT-002` was traced through `NETWORK_EVENT`, `DETECTIONS` and `ALERTS` using the same `event_id`.

Milestone records:
- `CORE_INTEGRATION_TEST_RESULT_2026-11-03.md` (events + detections)
- `10_Testing\Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md` (alerts)
- `10_Testing\DB_REST_Tests\2026-11-13_DB_REST_Read_Test_Result_v0.1.md` (REST reads)
- `10_Testing\Circuit_Breaker_Tests\2026-11-13_Circuit_Breaker_Test_Result_v0.1.md` (Circuit Breaker)
- `10_Testing\JWT_Tests\2026-11-17_JWT_Test_Result_v0.1.md` (JWT)
- `10_Testing\Dashboard_Tests\2026-11-19_Dashboard_Test_Result_v0.1.md` (dashboard)
- `10_Testing\Integration_Test_Results\2026-11-19_End_to_End\2026-11-19_End_to_End_Functional_Test_Result_v0.1.md` (full system)

---

# 2. Known-good technology baseline

- Windows
- Python 3.13.14
- Docker Desktop
- Redis Docker image: `redis:latest`
- Redis Python client: `redis==8.1.0`
- MySQL Community Server 26.10.0
- MySQL Windows service: `MySQL2610`
- MySQL port: `3306`
- SQLAlchemy: `2.1.6`
- PyMySQL: `1.2.3`
- pandas: `2.2.3`
- scikit-learn: `1.6.1`
- joblib: `1.6.0`
- numpy: `2.4.6`
- matplotlib: `3.10.0`

FastAPI/Uvicorn versions are recorded in:

```text
05_Backend_API\requirements.txt
```

Each component should use its own `.venv`.

---

# 3. Shared OneDrive root

All paths assume the shared project is synced locally under:

```powershell
$env:OneDrive\Distributed_Network_IDS_Project
```

Verify:

```powershell
Test-Path "$env:OneDrive\Distributed_Network_IDS_Project"
```

Expected:

```text
True
```

---

# 4. Important project files at this milestone

## Data

```text
03_Data\Demo_Sample\demo_network_events.csv
03_Data\Demo_Sample\demo_expected_results.csv
```

## ML

```text
04_ML_Model\04_ML_Model_deliverables\Model\ids_model.joblib
04_ML_Model\04_ML_Model_deliverables\requirements.txt
04_ML_Model\04_ML_Model_deliverables\README_ML.txt
04_ML_Model\04_ML_Model_deliverables\Evaluation\model_metrics.txt
04_ML_Model\04_ML_Model_deliverables\Evaluation\confusion_matrix.png
04_ML_Model\04_ML_Model_deliverables\Sample_Input\demo_predictions_all.csv
04_ML_Model\04_ML_Model_deliverables\Sample_Input\sample_prediction.txt
04_ML_Model\src\ml_service.py
```

`ml_service.py` is the current integration wrapper that turns the trained model into a Redis subscriber/publisher.

## Backend

```text
05_Backend_API\src\main.py
05_Backend_API\src\db_client.py              (single Backend -> DB Manager call point)
05_Backend_API\src\circuit_breaker.py        (CLOSED / OPEN / HALF_OPEN)
05_Backend_API\src\auth.py                   (bcrypt check, JWT create/verify)
05_Backend_API\requirements.txt
05_Backend_API\README_Backend.txt
```

Current endpoints:

```text
GET  /health                 (public)
POST /auth/login             (public: returns a JWT)
GET  /auth/me                (token)
POST /simulate               (token)
GET  /network_events   (proxied to DB Manager API)
GET  /detections       (proxied to DB Manager API)
GET  /alerts           (proxied to DB Manager API)
GET  /circuit-breaker/status (public)
```

Read routes and /simulate need `Authorization: Bearer <token>`.

All three read routes go through `db_client.get_from_db_manager()`, protected by the Circuit Breaker (3 failures -> OPEN, 15 s -> one trial call).

## DB Manager

```text
06_DB_Manager\src\SQLAlchemy_IDS_ConnectMySQL.py
06_DB_Manager\src\SQLAlchemy_IDS_CreateTables.py
06_DB_Manager\src\db_manager_service.py          (Redis subscriber, all 3 channels; writes)
06_DB_Manager\src\main.py                        (REST read API, port 8001)
06_DB_Manager\src\db_manager_retrieve.py         (Repository classes, incl. UsersRepository)
06_DB_Manager\src\create_user.py                (creates a login user with a bcrypt hash)
06_DB_Manager\tests\SQLAlchemy_IDS_Test.py
06_DB_Manager\database_design\IDS_ERD.png
06_DB_Manager\README_DB_Manager.txt
06_DB_Manager\requirements.txt
```

`SQLAlchemy_IDS_ConnectMySQL.py` reads the MySQL password from the `DB_PASSWORD` environment variable. Passwords must not be hardcoded in shared source code.

## Alert Service

```text
07_Alert_Service\src\alert_service.py
07_Alert_Service\requirements.txt
07_Alert_Service\README_Alert_Service.txt
```

## Frontend

```text
08_Frontend\ids-dashboard\src\App.jsx            (Sentinel IDS UI: overview, detections, alerts, system status)
08_Frontend\ids-dashboard\src\services\api.js    (Backend client: JWT, 401/503 handling)
08_Frontend\ids-dashboard\package.json + package-lock.json  (pinned versions)
08_Frontend\README_Frontend.txt
```

## Integration and testing

```text
09_Integration_and_Deployment\CORE_INTEGRATION_RUNBOOK.md
09_Integration_and_Deployment\2026-11-10_Alert_Service_Integration_Guide_v0.1.md
10_Testing\Alert_Service_Tests\test_alert_service_standalone.py
10_Testing\Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md
10_Testing\DB_REST_Tests\test_db_rest_read.py
10_Testing\DB_REST_Tests\2026-11-13_DB_REST_Read_Test_Result_v0.1.md
10_Testing\Circuit_Breaker_Tests\test_circuit_breaker.py
10_Testing\Circuit_Breaker_Tests\2026-11-13_Circuit_Breaker_Test_Result_v0.1.md
10_Testing\JWT_Tests\test_jwt_auth.py
10_Testing\JWT_Tests\2026-11-17_JWT_Test_Result_v0.1.md
```

---

# 5. Redis setup

Start Docker Desktop.

## One-time image pull

```powershell
docker pull redis:latest
```

## One-time container creation

```powershell
docker run -d --name ids-redis -p 127.0.0.1:6379:6379 redis:latest
```

## Start existing container

```powershell
docker start ids-redis
```

Verify:

```powershell
docker ps
```

Expected port mapping:

```text
127.0.0.1:6379->6379/tcp
```

Optional Redis ping:

```powershell
docker exec -it ids-redis redis-cli PING
```

Expected:

```text
PONG
```

---

# 6. MySQL setup

Working configuration used for the baseline:

- MySQL Community Server 26.10.0
- Config type: Development Computer
- TCP/IP enabled
- Port `3306`
- Windows firewall port opening disabled for local-only testing
- Named Pipe disabled
- Shared Memory disabled
- Windows service enabled
- Service name `MySQL2610`
- Start at Windows startup enabled
- Standard System Account
- MySQL live data stored locally under `C:\ProgramData\MySQL\...`
- Do not place the live MySQL data directory in OneDrive

Verify service:

```powershell
Get-Service MySQL2610
```

Expected:

```text
Running
```

Verify client:

```powershell
Test-Path "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe"
```

Expected:

```text
True
```

## Create the project database

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p
```

Then:

```sql
CREATE DATABASE IF NOT EXISTS ds_ids_project;
SHOW DATABASES LIKE 'ds_ids_project';
exit;
```

---

# 7. DB Manager setup

Navigate:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
```

Create environment:

```powershell
python -m venv .venv
```

Install runtime dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` (since 2026-11-17): `SQLAlchemy==2.1.6, PyMySQL==1.2.3, redis==8.1.0, fastapi==0.162.4, uvicorn==0.54.0, bcrypt==5.0.0`.
The same `.venv` runs both the Redis subscriber and the REST API.

```powershell
.\.venv\Scripts\python.exe -c "import fastapi, uvicorn, redis, sqlalchemy, pymysql; print('ok')"
```

## Set MySQL password for the current PowerShell session

```powershell
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Verify without printing the password:

```powershell
if ($env:DB_PASSWORD) { "DB_PASSWORD is set" } else { "DB_PASSWORD is NOT set" }
```

Important: `DB_PASSWORD` is session-specific. Set it again in each new PowerShell window used to start the DB Manager.

## Test SQLAlchemy connection

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from SQLAlchemy_IDS_ConnectMySQL import engine; from sqlalchemy import text; c=engine.connect(); print(c.execute(text('SELECT 1')).scalar()); c.close()"
```

Expected:

```text
1
```

## Create tables

```powershell
.\.venv\Scripts\python.exe src\SQLAlchemy_IDS_CreateTables.py
```

No visible output is expected on success.

Verify:

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SHOW TABLES;"
```

Expected:

```text
alerts
detections
network_event
users
```

Also confirm the ALERTS columns match the code (`create_all` never alters an existing table):

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; DESCRIBE alerts;"
```

Expected columns: `alert_id, event_id, confidence, prediction, alert_timestamp, received_at`.

## Test DB foundation

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
.\.venv\Scripts\python.exe tests\SQLAlchemy_IDS_Test.py
```

Known-good output:

```text
('1', 'Test', 'test1', None)
```

---

# 8. ML setup

Navigate:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\04_ML_Model"
```

Create environment:

```powershell
python -m venv .venv
```

Install Anthony's pinned model requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install -r ".\04_ML_Model_deliverables\requirements.txt"
```

Troubleshooting Note:
If either the requirments.txt fail to download or the model fails to verify do the following:
1. Delete the current .venv
2. Remake the .venv as instructed above
3. Ensure that the version of python on the machine is compatible with the library versions in requirments.txt

    1. Currently the scikit-learn library in the requirements.txt is not compatible with any python version after 3.12
4. If the python version on the machine is newer than 3.12, use pip to install the compatible version of the requirments libraries.
```powershell
.\.venv\Scripts\python.exe -m pip install required_library
```
After successfully get the requirments installed continue as instructed.

Install Redis integration dependency:

```powershell
.\.venv\Scripts\python.exe -m pip install redis==8.1.0
```

## Verify model

```powershell
.\.venv\Scripts\python.exe -c "import joblib; m=joblib.load(r'.\04_ML_Model_deliverables\Model\ids_model.joblib'); print(type(m)); print('Features expected:', m.n_features_in_); print('Feature names:', list(m.feature_names_in_))"
```

Expected:

```text
RandomForestClassifier
Features expected: 12
```

Expected features:

```text
sttl
ct_state_ttl
rate
dload
dttl
sload
sbytes
dmean
ct_srv_dst
smean
dbytes
ct_dst_src_ltm
```

## Verify one known event

```powershell
.\.venv\Scripts\python.exe -c "import joblib,pandas as pd; m=joblib.load(r'.\04_ML_Model_deliverables\Model\ids_model.joblib'); df=pd.read_csv(r'..\03_Data\Demo_Sample\demo_network_events.csv'); row=df[df['event_id']=='EVT-002'].iloc[0]; X=pd.DataFrame([[row[f] for f in m.feature_names_in_]],columns=m.feature_names_in_); p=int(m.predict(X)[0]); probs=m.predict_proba(X)[0]; print('Event:',row['event_id']); print('Prediction:','ATTACK' if p==1 else 'NORMAL'); print('Confidence:',round(float(probs[p]),4))"
```

Expected:

```text
Event: EVT-002
Prediction: ATTACK
Confidence: 1.0
```

---

# 9. Backend setup

Navigate:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\05_Backend_API"
```

Create environment if needed:

```powershell
python -m venv .venv
```

Install:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` includes `requests==2.34.2` (calls to the DB Manager API), `PyJWT==2.15.1` and `bcrypt==5.0.0` (login).

Start with a per-session secret (never saved to a file):

```powershell
$env:JWT_SECRET = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 48 | ForEach-Object {[char]$_})
```

Start:

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```

Health test:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected:

```text
status = ok
service = backend-api
```

---

# 10. Alert Service setup

Navigate:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\07_Alert_Service"
```

Create environment and install:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import redis; print(redis.__version__)"
```

Expected:

```text
8.1.0
```

No MySQL access or `DB_PASSWORD` is needed. The Alert Service talks only to Redis.

## Standalone test (Redis + Alert Service only; ML and DB Manager stopped)

Tab A:

```powershell
.\.venv\Scripts\python.exe src\alert_service.py
```

Second tab:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project"
.\07_Alert_Service\.venv\Scripts\python.exe 10_Testing\Alert_Service_Tests\test_alert_service_standalone.py
```

Expected:

```text
RESULT: PASS (6/6 checks)
```

---

# 11. DB Manager REST API setup (port 8001)

Uses the DB Manager `.venv` from section 7 (no new environment).

Navigate and set the password (needed in every new tab):

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Start (must be run from inside `06_DB_Manager`):

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
```

Health test:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
```

Expected:

```text
status = ok
service = dbmanager-api
```

Endpoints: `GET /health`, `/network_events`, `/detections`, `/alerts`, `/users/{username}` (internal: used only by Backend login).

Create a login user (once per database, `DB_PASSWORD` set):

```powershell
.\.venv\Scripts\python.exe src\create_user.py
``` Contract: `2026-11-11_DB_Manager_REST_Contract` (v0.2, as implemented).

Test (needs MySQL data, DB API on 8001, Backend on 8000):

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project"
.\05_Backend_API\.venv\Scripts\python.exe 10_Testing\DB_REST_Tests\test_db_rest_read.py
```

Expected: `RESULT: PASS (12/12 checks)`

---

# 11b. Dashboard setup (React)

Install **Node.js LTS** from nodejs.org (default options), then open a **new** PowerShell window.

```powershell
node -v
npm.cmd -v
```

PowerShell blocks `npm.ps1` by default, so always type `npm.cmd`.

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\08_Frontend\ids-dashboard"
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173 and sign in with a user from `create_user.py`.

- `node_modules` is created inside OneDrive. It is listed in `.gitignore` but OneDrive still syncs it. Never copy it into the submission.
- When downloading the project files one by one, browsers may rename `.gitignore` / `.env.example` (leading dot). Check that both names are correct.

Test: `10_Testing\Dashboard_Tests\2026-11-17_Dashboard_Test_Checklist_v0.2.md` (11 steps).

---

# 12. Redis contracts

## `network.events`

Publisher:
- Backend

Subscribers:
- ML Service
- DB Manager

Payload shape:

```json
{
  "event_id": "EVT-002",
  "timestamp": "2026-11-03T12:06:07",
  "features": {
    "sttl": 254.0,
    "ct_state_ttl": 2.0,
    "rate": 20.607666,
    "dload": 0.0,
    "dttl": 0.0,
    "sload": 10551.125,
    "sbytes": 1280.0,
    "dmean": 0.0,
    "ct_srv_dst": 1.0,
    "smean": 64.0,
    "dbytes": 0.0,
    "ct_dst_src_ltm": 2.0
  }
}
```

## `detection.results`

Publisher:
- ML Service

Subscribers:
- DB Manager
- Alert Service

Payload shape:

```json
{
  "event_id": "EVT-002",
  "prediction": "ATTACK",
  "confidence": 1.0,
  "timestamp": "2026-11-03T12:06:07"
}
```

`confidence` means probability of the predicted class.

## `security.alerts`

Publisher:
- Alert Service (only when prediction = ATTACK)

Subscriber:
- DB Manager

Payload shape (same four fields; `timestamp` = time the alert was raised):

```json
{
  "event_id": "EVT-002",
  "prediction": "ATTACK",
  "confidence": 1.0,
  "timestamp": "2026-11-10T16:42:35"
}
```

---

# 13. Integration issues already resolved

## 13.1 `model_version` mismatch (2026-11-03)

The first detection persistence attempt failed with:

```text
'model_version' is an invalid keyword argument for Detections
```

Cause:
- the DB integration wrapper tried to write `model_version`
- Lawson's final `Detections` model did not expose that field

Resolution:
- removed `model_version` from `db_manager_service.py`
- no database redesign was required

This is useful evidence of a real interface/schema mismatch discovered during independent module integration.

## 13.2 Alerts = 0 while detections = 5 (2026-11-10)

Cause:
- the Alert Service process had been stopped before `/simulate`
- Redis Pub/Sub does not store messages, so the detections it missed were never alerted

Resolution:
- clean shutdown and ordered restart
- mandatory pre-flight check `PUBSUB NUMSUB` = 2 / 2 / 1 before every `/simulate`

This is useful evidence of Pub/Sub's at-most-once delivery (consistency-model discussion).

## 13.3 REST code never run on the integration machine (2026-11-13)

Cause:
- the DB Manager `.venv` had no `fastapi`/`uvicorn` and the Backend `.venv` had no `requests`
- `06_DB_Manager\requirements.txt` listed an unused `mysql==0.0.3` package and was missing `redis==8.1.0`

Resolution:
- installed the missing packages; corrected `requirements.txt`
- every component's dependencies are now checked with an import one-liner before first run

## 13.5 Plain-text test user in USERS (2026-11-17)

Cause:
- `SQLAlchemy_IDS_Test.py` inserts user `Test` with a plain-text password, which violates the "passwords stored as hashes" requirement

Resolution:
- deleted the row; login users are created only with `create_user.py` (bcrypt)
- do not run `SQLAlchemy_IDS_Test.py` against the demo database (or change it to clean up after itself)

## 13.4 Every Backend read took ~2 s (2026-11-13)

Cause:
- `DB_MANAGER_URL = "http://localhost:8001"`. On Windows `localhost` is tried on IPv6 (::1) first; uvicorn listens only on IPv4, so each call waited ~2 s for the IPv6 attempt to fail

Resolution:
- `DB_MANAGER_URL = "http://127.0.0.1:8001"` in `db_client.py`. Measured 2.02 s -> 0.02 s per read
- Other services still use `localhost` for Redis; there it costs ~2 s only on the first connection, so it was left unchanged

---

# 14. Repeated test behavior

The DB Manager checks existing records by `event_id`.

First run:

```text
Action: INSERTED
```

Later runs:

```text
Action: UPDATED
```

Both are expected. This applies to NETWORK_EVENT, DETECTIONS and ALERTS.

---

# 15. Direct persistence verification

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT COUNT(*) AS events FROM network_event; SELECT COUNT(*) AS detections FROM detections; SELECT COUNT(*) AS alerts FROM alerts; SELECT n.event_id, d.prediction, d.confidence, d.detection_timestamp, a.alert_id, a.alert_timestamp, a.received_at AS alert_received_at FROM network_event n JOIN detections d ON d.event_id = n.event_id LEFT JOIN alerts a ON a.event_id = n.event_id ORDER BY n.event_id;"
```

Expected:

```text
events = 5
detections = 5
alerts = 4
```

## Trace `EVT-002`

Expected:
- `EVT-002` exists in NETWORK_EVENT, DETECTIONS and ALERTS
- prediction = `ATTACK`
- confidence = `1`
- alert_id = `A-002`
- `EVT-003` has no alert (NORMAL)

---

# 16. Not yet implemented

This baseline does not yet include:

- Docker Compose
- Data-integrity validation and ML-output validation (Planner, 05 bucket)
- final presentation/submission

---

# 17. Shutdown

Ctrl+C is often ignored by services blocked on Redis. Use the CLEAN SHUTDOWN block in `CORE_INTEGRATION_RUNBOOK.md`:
- force-stop IDS processes
- free ports 8000 and 8001
- run `docker restart ids-redis`

Stop Redis:

```powershell
docker stop ids-redis
```

MySQL may remain running as its Windows service.

---

# 18. Security/repository rules

Never store:
- MySQL passwords
- JWT secrets
- credentials
- private keys

inside shared source files.

Do not package these as final deliverables:

```text
.venv
__pycache__
local MySQL data directory
```

---

# 19. Definition of reproducibility success

Another teammate should be able to independently demonstrate:

- MySQL running
- Redis running
- DB Manager connected to Redis + MySQL (3 channels)
- ML Service connected to Redis
- Alert Service connected to Redis (standalone test 6/6)
- Backend `/health` works
- pre-flight `PUBSUB NUMSUB` = 2 / 2 / 1
- `/simulate` publishes five events
- ML processes all five
- Alert Service raises four alerts
- MySQL contains 5 `network_event`, 5 `detections`, 4 `alerts` rows
- `EVT-002` traces through all three tables using the same `event_id`
- DB Manager API `/health` works on 8001
- Backend `/network_events`, `/detections`, `/alerts` return 5 / 5 / 4 (REST test 12/12)
- Circuit Breaker test 11/11 (opens after 3 failures, fast-fails, recovers)
- JWT test 14/14; full flow with login: `/simulate` with token -> fresh alerts read back with token
- Dashboard: sign in at http://localhost:5173, Run simulation -> fresh detections/alerts appear; DB Manager down -> DB LINK: OPEN
