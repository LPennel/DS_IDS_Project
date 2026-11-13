# Distributed IDS Core Integration Runbook
## Exact commands for every future test run

**Version:** 2026-11-10 (adds Alert Service + `security.alerts`)
**Previous version:** 2026-11-03 (saved in `10_Testing\Integration_Test_Results\2026-11-03_Core_Integration\`)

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
      |--------------------> DB Manager -> DETECTIONS
      v
Alert Service (only if ATTACK)
      |
      v
Redis security.alerts
      |
      v
DB Manager -> ALERTS
      |
      v
MySQL
```

You need **5 terminal tabs**:

- Control (all commands)
- C: DB Manager
- D: ML Service
- A: Alert Service
- E: Backend

---

# CLEAN SHUTDOWN (use this, not Ctrl+C)

Services blocked on Redis often ignore Ctrl+C on Windows. Run this from the Control tab:

```powershell
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -match "ml_service|db_manager_service|alert_service|uvicorn|spawn_main|redis-cli|Distributed_Network_IDS_Project" -and $_.ProcessId -ne $PID } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }

docker restart ids-redis
```

Then close the old service tabs.

Verify it is clean:

```powershell
docker exec ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts
```

Expected: `0 / 0 / 0`. Port 8000 must be free.

Also do this **before** a test run if anything was left running.

---

# STARTUP ORDER

## 1. Verify MySQL

```powershell
Get-Service MySQL2610        # Running
Start-Service MySQL2610      # only if Stopped
```

## 2. Start Redis

Open Docker Desktop first.

```powershell
docker start ids-redis
docker exec ids-redis redis-cli PING     # PONG
```

## 3. Tab C: DB Manager

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
.\.venv\Scripts\python.exe src\db_manager_service.py
```

Expected:

```text
Connected to Redis.
Connected to MySQL through SQLAlchemy.
DB Manager listening on:
- network.events
- detection.results
- security.alerts
Press Ctrl+C to stop.
```

## 4. Tab D: ML Service

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\04_ML_Model"
.\.venv\Scripts\python.exe src\ml_service.py
```

Expected:

```text
ML model loaded successfully.
Expected features: 12
Connected to Redis.
Listening on 'network.events'...
```

## 5. Tab A: Alert Service

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\07_Alert_Service"
.\.venv\Scripts\python.exe src\alert_service.py
```

Expected:

```text
Connected to Redis.
Alert Service listening on 'detection.results'...
Alerts will be published to 'security.alerts'.
```

## 6. Tab E: Backend

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\05_Backend_API"
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```

Expected: `Application startup complete.`

---

## 7. Tab F: Data retrieveal API

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
```
---

# PRE-FLIGHT (mandatory before every /simulate)

From the Control tab:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8001/health
docker exec ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts
```

Required:

```text
ok  backend-api
network.events     2   (ML + DB Manager)
detection.results  2   (Alert Service + DB Manager)
security.alerts    1   (DB Manager)
```

| If you see | Meaning | Fix |
|---|---|---|
| `detection.results 1` | Alert Service not running | Start Tab A |
| `detection.results 3` | duplicate Alert Service or leftover `redis-cli SUBSCRIBE` | Clean shutdown, restart |
| `security.alerts 0` | DB Manager not running, or old code | Restart Tab C |
| `network.events 1` | ML or DB Manager not running | Start the missing one |

**Do not simulate until it reads 2 / 2 / 1.** Redis Pub/Sub does not store messages, so anything published while a subscriber is down is lost.

Optional demo listener (makes `security.alerts` show 2):

```powershell
docker exec -it ids-redis redis-cli SUBSCRIBE security.alerts
```

---

# TRIGGER SIMULATION

```powershell
Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate
```

Expected: `completed  network.events  5  {EVT-001 ... EVT-005}`

---

---

# READ FROM DATABASE (ONLY AFTER SIMULATION IS RAN)

Read Alerts
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/alerts
```
Expected:
status    alerts
------    ----------
completed {@{alert_id=A-001; event_id=EVT-001; confidence=0.82; prediction=ATTACK; alert_timestamp=2026-11-13T12:19:...

Can also be run for network events using:
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/network_events
```

Can also be run for detections using:
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/detections
```

---

# EXPECTED SERVICE OUTPUT

| Tab | Expect |
|---|---|
| D: ML | 5× `DETECTION COMPLETE` |
| A: Alert | 4× `SECURITY ALERT RAISED` (EVT-001, 002, 004, 005), each `Subscribers that received it: 1`; 1× `NO ALERT` (EVT-003) |
| C: DB Manager | 5× `NETWORK EVENT STORED`, 5× `DETECTION STORED`, 4× `ALERT STORED`, 0× `DB MANAGER ERROR` |

The first run shows `Action: INSERTED`. Repeat runs show `Action: UPDATED`. Both are valid.

Expected ML results:

```text
EVT-001  ATTACK  0.8200
EVT-002  ATTACK  1.0000
EVT-003  NORMAL  0.5400
EVT-004  ATTACK  1.0000
EVT-005  ATTACK  0.6935
```

---

# VALIDATION

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT COUNT(*) AS events FROM network_event; SELECT COUNT(*) AS detections FROM detections; SELECT COUNT(*) AS alerts FROM alerts; SELECT n.event_id, d.prediction, d.confidence, d.detection_timestamp, a.alert_id, a.alert_timestamp, a.received_at AS alert_received_at FROM network_event n JOIN detections d ON d.event_id = n.event_id LEFT JOIN alerts a ON a.event_id = n.event_id ORDER BY n.event_id;"
```

Expected:

```text
events 5 | detections 5 | alerts 4
EVT-001  ATTACK  0.82    A-001
EVT-002  ATTACK  1       A-002
EVT-003  NORMAL  0.54    NULL
EVT-004  ATTACK  1       A-004
EVT-005  ATTACK  0.6935  A-005
```

Check that all timestamps are later than the `Get-Date` time and that `detection_timestamp <= alert_timestamp <= alert_received_at`.

Known-good run: `10_Testing\Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md`

---

# TROUBLESHOOTING

| Symptom | Cause | Fix |
|---|---|---|
| alerts = 0, detections = 5 | Alert Service was not running at `/simulate` | Pre-flight check, start Tab A, simulate again |
| Ctrl+C does nothing | service blocked waiting on Redis | Use CLEAN SHUTDOWN |
| A service window stops printing | old console QuickEdit mode froze it after a click | Press Esc. Prevent it with `Set-ItemProperty HKCU:\Console QuickEdit 0`, or use Windows Terminal |
| `DB_PASSWORD environment variable is not set` | new PowerShell window | Re-run the two `$secure` / `$env:DB_PASSWORD` lines in Tab C |
| Docker unavailable | Docker Desktop not ready | Open Docker Desktop, wait, `docker start ids-redis` |
| First event about 2 s slower than the rest | each service's first Redis connection (likely `localhost` tries IPv6 first) | Harmless. Later publishes reuse the connection |

---

# PASS CRITERIA

- [ ] Backend health = ok
- [ ] Pre-flight NUMSUB = 2 / 2 / 1
- [ ] `/simulate` reports 5 published
- [ ] ML processes 5
- [ ] Alert Service raises 4 alerts, 1 NO ALERT
- [ ] DB Manager stores 5 / 5 / 4 with no errors
- [ ] MySQL counts 5 / 5 / 4
- [ ] EVT-002 traces NETWORK_EVENT → DETECTIONS → ALERTS (A-002)
- [ ] EVT-003 has no alert

---

# SHUTDOWN

Use CLEAN SHUTDOWN at the top of this file, then:

```powershell
docker stop ids-redis
```

MySQL may remain running as a Windows service.
