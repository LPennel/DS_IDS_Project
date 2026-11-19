# Distributed IDS Core Integration Runbook
## Exact commands for every future test run

**Version:** 2026-11-19 (adds the React dashboard, Tab G)
**Earlier 2026-11-17:** JWT login (every Backend route except /health and /circuit-breaker/status needs a token)
**Earlier 2026-11-13:** Circuit Breaker on Backend -> DB Manager REST
**Also 2026-11-13:** DB Manager REST read API on port 8001 + Backend read routes
**Earlier versions:** 2026-11-10 (Alert Service), 2026-11-03 (core)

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
      |
      v
DB Manager REST API (8001)  <--REST + Circuit Breaker--  Backend (8000)  <--JWT--  Dashboard (5173)
```

You need **6 terminal tabs** (all PowerShell: the prompt must start with `PS`):

- Control (all commands)
- C: DB Manager
- D: ML Service
- A: Alert Service
- E: Backend (8000)
- F: DB Manager REST API (8001)
- G: Dashboard (React, 5173)

---

# CLEAN SHUTDOWN (use this, not Ctrl+C)

Services blocked on Redis often ignore Ctrl+C on Windows. Run this from the Control tab:

```powershell
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -match "ml_service|db_manager_service|alert_service|uvicorn|spawn_main|redis-cli|Distributed_Network_IDS_Project" -and $_.ProcessId -ne $PID } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Get-NetTCPConnection -LocalPort 8000,8001,5173 -State Listen -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }

docker restart ids-redis
```

Then close the old service tabs.

Verify it is clean:

```powershell
docker exec ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts
```

Expected: `0 / 0 / 0`. Ports 8000 and 8001 must be free:

```powershell
Get-NetTCPConnection -LocalPort 8000,8001 -State Listen -ErrorAction SilentlyContinue   # prints nothing
```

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
$env:JWT_SECRET = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 48 | ForEach-Object {[char]$_})
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```

Expected: `Application startup complete.`

`JWT_SECRET` is a random secret for this session only (never saved to a file). If it is missing the Backend refuses to start. Restarting the Backend creates a new secret, so everyone must log in again.

---

## 7. Tab F: DB Manager REST API (port 8001)

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
```

Expected: `Uvicorn running on http://127.0.0.1:8001` … `Application startup complete.`

Start it from inside `06_DB_Manager` exactly as shown. `src.main:app` uses package-relative imports and fails if started any other way.

## 7b. Tab G: Dashboard (5173)

One time only (after a fresh copy): `npm.cmd install` in the same folder.

```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\08_Frontend\ids-dashboard"
npm.cmd run dev
```

Expected: `VITE v8.3.8 ready` and `Local: http://localhost:5173/`. Open that address in Chrome or Edge and sign in.
Use `npm.cmd`, not `npm`: PowerShell blocks `npm.ps1` by default.

---

# ONE-TIME: create a login user

Only needed once per database (passwords are stored as bcrypt hashes). In a tab with `DB_PASSWORD` set, from `06_DB_Manager`:

```powershell
.\.venv\Scripts\python.exe src\create_user.py
```

Enter a username and a password of 8+ characters (input is hidden). Running it again for the same user offers a password reset.

---

# PRE-FLIGHT (mandatory before every /simulate)

From the Control tab:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8001/health
Invoke-RestMethod http://127.0.0.1:8000/circuit-breaker/status      # state = CLOSED
docker exec ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts
```

Required:

```text
ok  backend-api
ok  dbmanager-api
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

# LOG IN (once per Backend start; token valid 60 min)

```powershell
$pw = Read-Host "Login password" -AsSecureString
$body = @{ username = "Saif"; password = [System.Net.NetworkCredential]::new("", $pw).Password } | ConvertTo-Json
$login = Invoke-RestMethod -Method Post http://127.0.0.1:8000/auth/login -ContentType "application/json" -Body $body
Remove-Variable body, pw
$H = @{ Authorization = "Bearer $($login.access_token)" }
```

Use your own username. Every command below passes `-Headers $H`.

---

# TRIGGER SIMULATION

```powershell
Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate -Headers $H
```

Expected: `completed  network.events  5  {EVT-001 ... EVT-005}`

---

---

# READ FROM DATABASE THROUGH THE BACKEND (after /simulate)

Path: Backend (8000) -> REST -> DB Manager API (8001) -> MySQL. The Backend never queries MySQL directly.

Quick counts (expect 5 / 5 / 4):
```powershell
"events:     " + (Invoke-RestMethod http://127.0.0.1:8000/network_events -Headers $H).events.Count
"detections: " + (Invoke-RestMethod http://127.0.0.1:8000/detections -Headers $H).detections.Count
"alerts:     " + (Invoke-RestMethod http://127.0.0.1:8000/alerts -Headers $H).alerts.Count
```

Automated test (12 checks, saves evidence):
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project"
.\05_Backend_API\.venv\Scripts\python.exe 10_Testing\DB_REST_Tests\test_db_rest_read.py
```
Expected: `RESULT: PASS (12/12 checks)`. The test asks for your login username and password first.

JWT test (14 checks):
```powershell
.\05_Backend_API\.venv\Scripts\python.exe 10_Testing\JWT_Tests\test_jwt_auth.py
```
Expected: `RESULT: PASS (14/14 checks)`

Read Alerts
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/alerts -Headers $H
```
Expected:
status    alerts
------    ----------
completed {@{alert_id=A-001; event_id=EVT-001; confidence=0.82; prediction=ATTACK; alert_timestamp=2026-11-13T12:19:...

Can also be run for network events using:
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/network_events -Headers $H
```

Can also be run for detections using:
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/detections -Headers $H
```

---

# CIRCUIT BREAKER DEMO (optional, ~1 min)

```powershell
.\05_Backend_API\.venv\Scripts\python.exe 10_Testing\Circuit_Breaker_Tests\test_circuit_breaker.py
```
Follow the prompts: stop Tab F with Ctrl+C (leave it stopped), then restart it only when asked.
Expected: `RESULT: PASS (11/11 checks)`. Tab E prints `CIRCUIT BREAKER [db-manager]: CLOSED -> OPEN -> HALF_OPEN -> CLOSED`.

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
| Backend `/alerts` etc. -> HTTP 503 "DB Manager unavailable (ConnectionError)" | DB Manager API (Tab F, 8001) is down | Start Tab F |
| Dashboard: "No response from the Backend" | Backend (Tab E) not running, or it crashed on a request | Check Tab E; start it with `JWT_SECRET` |
| Dashboard: red banner "circuit OPEN" | DB Manager API (Tab F) down | Start Tab F; the banner clears within ~20 s |
| `npm : ... npm.ps1 cannot be loaded` | PowerShell script policy | Use `npm.cmd` |
| Dashboard returns to sign-in "session has expired" | Backend restarted (new JWT secret) or token older than 60 min | Sign in again |
| HTTP 401 "Not authenticated" | no token sent, or the Backend was restarted (new secret) | Log in again (LOG IN section) and pass `-Headers $H` |
| HTTP 401 "Token expired, please log in again" | token older than 60 min | Log in again |
| Backend does not start: `JWT_SECRET environment variable is not set` | secret line skipped in Tab E | Run the `$env:JWT_SECRET = ...` line, start again |
| Login -> HTTP 503 | DB Manager API (Tab F) down: login reads the user through it | Start Tab F |
| mysql `-e` with `"Test"` -> "Unknown column" | this MySQL treats double quotes as identifiers | In PowerShell single-quoted SQL, write text values as `''Test''` |
| Backend -> HTTP 503 "circuit OPEN, retry in N s" | Circuit Breaker opened after 3 failures | Start Tab F; the breaker closes by itself within 15 s (one trial call) |
| `ModuleNotFoundError: fastapi` (DB API) or `requests` (Backend) | package missing in that component's `.venv` | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` in that folder |
| Commands print "is not recognized as an internal or external command" | tab is Command Prompt, not PowerShell | Type `powershell`, or open a Windows PowerShell tab |
| First event about 2 s slower than the rest | each service's first Redis connection (likely `localhost` tries IPv6 first) | Harmless. Later publishes reuse the connection |

---

# PASS CRITERIA

- [ ] Backend health = ok
- [ ] DB Manager API health = ok
- [ ] Pre-flight NUMSUB = 2 / 2 / 1
- [ ] `/simulate` reports 5 published
- [ ] ML processes 5
- [ ] Alert Service raises 4 alerts, 1 NO ALERT
- [ ] DB Manager stores 5 / 5 / 4 with no errors
- [ ] MySQL counts 5 / 5 / 4
- [ ] EVT-002 traces NETWORK_EVENT → DETECTIONS → ALERTS (A-002)
- [ ] EVT-003 has no alert
- [ ] Backend read routes return 5 / 5 / 4 (REST test 12/12)
- [ ] Circuit breaker status = CLOSED
- [ ] JWT test 14/14 (no token -> 401, valid login -> token, token -> 200)
- [ ] Dashboard checklist 11/11 (sign in, Run simulation, fresh data, DB LINK OPEN/CLOSED, sign out)

---

# SHUTDOWN

Use CLEAN SHUTDOWN at the top of this file, then:

```powershell
docker stop ids-redis
```

MySQL may remain running as a Windows service.
