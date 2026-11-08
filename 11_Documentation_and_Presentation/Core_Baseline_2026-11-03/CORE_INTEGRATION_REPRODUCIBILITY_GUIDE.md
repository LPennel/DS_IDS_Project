# Distributed Network Intrusion Detection and Alerting System
## Core Integration Reproducibility Guide

**Project:** CS512A Distributed Network Intrusion Detection and Alerting System  
**Baseline date:** 2026-11-03  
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
      |-------------------------> DB Manager
      |                              |
      v                              v
ML Detection Service            NETWORK_EVENT
      |
      | publish: detection.results
      v
Redis Pub/Sub
      |
      v
DB Manager
      |
      v
DETECTIONS
      |
      v
MySQL
```

Five demo events (`EVT-001` through `EVT-005`) were published, classified, and persisted.

Successful direct MySQL verification:

```text
network_event_count = 5
detection_count     = 5
```

Known-good detection output:

```text
EVT-001  ATTACK  0.82
EVT-002  ATTACK  1.00
EVT-003  NORMAL  0.54
EVT-004  ATTACK  1.00
EVT-005  ATTACK  0.6935
```

`EVT-002` was successfully traced through `NETWORK_EVENT` and `DETECTIONS` using the same `event_id`.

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
05_Backend_API\requirements.txt
05_Backend_API\README_Backend.txt
```

Current endpoints:

```text
GET  /health
POST /simulate
```

## DB Manager

```text
06_DB_Manager\src\SQLAlchemy_IDS_ConnectMySQL.py
06_DB_Manager\src\SQLAlchemy_IDS_CreateTables.py
06_DB_Manager\src\db_manager_service.py
06_DB_Manager\tests\SQLAlchemy_IDS_Test.py
06_DB_Manager\database_design\IDS_ERD.png
06_DB_Manager\README_DB_Manager.txt
06_DB_Manager\requirements.txt
```

`SQLAlchemy_IDS_ConnectMySQL.py` reads the MySQL password from the `DB_PASSWORD` environment variable. Passwords must not be hardcoded in shared source code.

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
.\.venv\Scripts\python.exe -m pip install SQLAlchemy==2.1.6 PyMySQL==1.2.3 redis==8.1.0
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

# 10. Redis contracts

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
- Alert Service later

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

---

# 11. Integration issue already resolved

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

---

# 12. Repeated test behavior

The DB Manager checks existing records by `event_id`.

First run:

```text
Action: INSERTED
```

Later runs:

```text
Action: UPDATED
```

Both are expected.

---

# 13. Direct persistence verification

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT COUNT(*) AS network_event_count FROM network_event; SELECT COUNT(*) AS detection_count FROM detections; SELECT event_id, prediction, confidence FROM detections ORDER BY event_id;"
```

Expected:

```text
network_event_count = 5
detection_count = 5
```

## Trace `EVT-002`

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT event_id, event_timestamp, received_at FROM network_event WHERE event_id='EVT-002'; SELECT event_id, prediction, confidence, detection_timestamp, received_at FROM detections WHERE event_id='EVT-002';"
```

Expected:
- `EVT-002` exists in both tables
- prediction = `ATTACK`
- confidence = `1`

---

# 14. Not yet implemented

This baseline does not yet include:

- Alert Service
- `security.alerts` persistence
- DB Manager REST read API
- Backend -> DB Manager REST integration
- Circuit Breaker
- JWT authentication
- React dashboard
- Docker Compose
- final full-system test
- final presentation/submission

---

# 15. Shutdown

Stop Python services using:

```text
Ctrl+C
```

If a service appears stuck:

```powershell
Get-CimInstance Win32_Process |
Where-Object { $_.Name -eq "python.exe" -or $_.Name -eq "pythonw.exe" } |
Select-Object ProcessId, CommandLine |
Format-List
```

Identify the service by command line before terminating anything.

Stop Redis:

```powershell
docker stop ids-redis
```

MySQL may remain running as its Windows service.

---

# 16. Security/repository rules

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

# 17. Definition of reproducibility success

Another teammate should be able to independently demonstrate:

- MySQL running
- Redis running
- DB Manager connected to Redis + MySQL
- ML Service connected to Redis
- Backend `/health` works
- `/simulate` publishes five events
- ML processes all five
- MySQL contains five `network_event` rows
- MySQL contains five `detections` rows
- `EVT-002` traces through both tables using the same `event_id`
