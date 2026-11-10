# Distributed IDS Core Integration Runbook
## Exact commands for every future test run

Use this file after the machine has already been set up once.

---

# Test flow

```text
FastAPI Backend
      |
      v
Redis network.events
      |--------------------> DB Manager -> NETWORK_EVENT
      v
ML Service
      |
      v
Redis detection.results
      |
      v
DB Manager -> DETECTIONS
      |
      v
MySQL
```

---

# STARTUP ORDER

## 1. Verify MySQL

```powershell
Get-Service MySQL2610
```

Expected:

```text
Running
```

If stopped:

```powershell
Start-Service MySQL2610
```

---

## 2. Start Redis

Open Docker Desktop first.

```powershell
docker start ids-redis
docker ps
```

Expected:

```text
ids-redis
127.0.0.1:6379->6379/tcp
```

Optional:

```powershell
docker exec -it ids-redis redis-cli PING
```

Expected:

```text
PONG
```

---

## 3. Start DB Manager

Open a dedicated PowerShell window:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
```

Set MySQL password for this window:

```powershell
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Verify:

```powershell
if ($env:DB_PASSWORD) { "DB_PASSWORD is set" } else { "DB_PASSWORD is NOT set" }
```

Start:

```powershell
.\.venv\Scripts\python.exe src\db_manager_service.py
```

Expected:

```text
Connected to Redis.
Connected to MySQL through SQLAlchemy.
DB Manager listening on:
- network.events
- detection.results
Press Ctrl+C to stop.
```

Leave this window open.

---

## 4. Start ML Service

Open another PowerShell window:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\04_ML_Model"
```

Start:

```powershell
.\.venv\Scripts\python.exe src\ml_service.py
```

Expected:

```text
ML model loaded successfully.
Expected features: 12
Connected to Redis.
Listening on 'network.events'...
Press Ctrl+C to stop.
```

Leave this window open.

---

## 5. Start Backend

Open another PowerShell window:

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\05_Backend_API"
```

Set MySQL password for this window:

```powershell
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Start:

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```

Expected:

```text
Uvicorn running on http://127.0.0.1:8000
Application startup complete.
```

Leave this window open.

---

## 6. Backend health check

Open another PowerShell window:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected:

```text
status  service
ok      backend-api
```

---

## 7. Optional live detection listener

Useful during demos:

```powershell
docker exec -it ids-redis redis-cli SUBSCRIBE detection.results
```

Expected initial output:

```text
subscribe
detection.results
1
```

Leave it open.

---

## 8. Trigger simulation

Only after DB Manager and ML Service are listening:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate
```

Expected:

```text
status          completed
channel         network.events
published_count 5
events          EVT-001 ... EVT-005
```

Detections Read
```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/detections
```

Expected:
```text
status    detections
------    ----------
completed {@{detection_id=D-001; event_id=EVT-001; prediction=ATTACK; co...
```


Network Events Read
```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/detections
```

Expected:
```text
status    detections
------    ----------
completed {@{event_id=EVT-001; event_timestamp=2026-11-10T14:19:17}, @{e...

---

## 9. Expected ML output

```text
EVT-001  ATTACK  0.8200
EVT-002  ATTACK  1.0000
EVT-003  NORMAL  0.5400
EVT-004  ATTACK  1.0000
EVT-005  ATTACK  0.6935
```

---

## 10. Expected DB Manager output

First successful run:

```text
Action: INSERTED
```

Repeated runs:

```text
Action: UPDATED
```

Both are valid.

Look for:

```text
NETWORK EVENT STORED
```

and:

```text
DETECTION STORED
```

---

# VALIDATION

## 11. Verify MySQL counts and detections

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT COUNT(*) AS network_event_count FROM network_event; SELECT COUNT(*) AS detection_count FROM detections; SELECT COUNT(*) AS alert_count FROM alerts; SELECT event_id, prediction, confidence FROM detections ORDER BY event_id;"
```

Expected:

```text
network_event_count = 5
detection_count = 5
```

Expected rows:

```text
EVT-001  ATTACK  0.82
EVT-002  ATTACK  1
EVT-003  NORMAL  0.54
EVT-004  ATTACK  1
EVT-005  ATTACK  0.6935
```

---

## 12. Trace EVT-002

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT event_id, event_timestamp, received_at FROM network_event WHERE event_id='EVT-002'; SELECT event_id, prediction, confidence, detection_timestamp, received_at FROM detections WHERE event_id='EVT-002';"
```

Pass criteria:

```text
EVT-002 exists in network_event
EVT-002 exists in detections
prediction = ATTACK
confidence = 1
```

---

# TROUBLESHOOTING

## DB_PASSWORD is not set

If you see:

```text
RuntimeError: DB_PASSWORD environment variable is not set.
```

Run in the DB Manager PowerShell window:

```powershell
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Then restart DB Manager.

---

## Docker is unavailable

1. Open Docker Desktop.
2. Wait until the engine is ready.
3. Run:

```powershell
docker ps
docker start ids-redis
```

---

## Messages appear to be missing

Redis Pub/Sub is transient.

Always start these before `/simulate`:

1. DB Manager
2. ML Service

---

## Need to identify a stuck Python service

```powershell
Get-CimInstance Win32_Process |
Where-Object { $_.Name -eq "python.exe" -or $_.Name -eq "pythonw.exe" } |
Select-Object ProcessId, CommandLine |
Format-List
```

Identify the service from its command line before stopping anything.

---

# SHUTDOWN

Stop:
- Backend
- ML Service
- DB Manager
- optional Redis listener

with:

```text
Ctrl+C
```

Stop Redis:

```powershell
docker stop ids-redis
```

MySQL may remain running as a Windows service.

---

# PASS CRITERIA

A test run passes when all are true:

- Backend health check = OK
- `/simulate` reports 5 published events
- ML processes all 5
- DB Manager processes `network.events`
- DB Manager processes `detection.results`
- MySQL `network_event` count = 5
- MySQL `detections` count = 5
- `EVT-002` traces through both tables
