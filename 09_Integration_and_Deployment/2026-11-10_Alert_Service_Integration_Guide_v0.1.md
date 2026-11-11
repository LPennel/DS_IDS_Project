# Alert Service Integration: Step-by-Step Guide v0.1
**Date:** 2026-11-10 · **Builds on:** `CORE_INTEGRATION_RUNBOOK.md` (2026-11-03 baseline, no JWT/Circuit Breaker)
**Scope:** Alert Service + `security.alerts` persistence ONLY

> This guide replaces `2026-11-10_Install_Guide_v0.1.md` and `Local_Restart_Runbook_v0.2.md` **for today's work**.
> Those two assumed a larger bundle (JWT, Circuit Breaker, REST API, repositories.py). Do not mix the two.

**Planner tasks this closes**
| Task | Owner | Checklist items covered |
|---|---|---|
| Build Alert Service | Anthony | Subscribe detection.results · alert only when ATTACK · publish security.alerts |
| Persist security alerts | Lawson | Subscribe security.alerts · store in ALERTS · preserve event_id · dual timestamps |
| Complete full alert flow integration | Team | ATTACK → Alert Service → security.alerts → DB Manager → ALERTS |

```text
Backend /simulate ──> network.events ──┬──> ML ──> detection.results ──┬──> Alert Service ──(ATTACK only)──> security.alerts
                                       │                                │                                         │
                                       └──> DB Manager <────────────────┴─────────────────────────────────────────┘
                                              │ NETWORK_EVENT, DETECTIONS, ALERTS
                                              v
                                            MySQL
```

**Files in this drop**
| File | Goes to | Owner reviews |
|---|---|---|
| `src\alert_service.py`, `requirements.txt`, `README_Alert_Service.txt` | `07_Alert_Service\` | Anthony |
| `src\db_manager_service.py` (replaces the old one: +1 channel, +`save_alert()`) | `06_DB_Manager\` | Lawson |
| `README_DB_Manager_v0.2_alerts_addition.txt` | `06_DB_Manager\` | Lawson |
| `test_alert_service_standalone.py` | `10_Testing\Alert_Service_Tests\` | Anthony |
| `2026-11-10_Alert_Integration_Test_Result_v0.1.md` | `10_Testing\Alert_Service_Tests\` | Team |
| this guide | `09_Integration_and_Deployment\` | Saif |

---

## STEP 0: Make sure you're starting from the 11-03 baseline

```powershell
$DST = "$env:OneDrive\Distributed_Network_IDS_Project"
Test-Path "$DST\06_DB_Manager\src\repositories.py"      # must be False
Get-ChildItem "$DST\07_Alert_Service" -Recurse -File -ErrorAction SilentlyContinue | Select-Object FullName
```

**Stop and tell me if:**
- `repositories.py` exists. That means the earlier JWT/CB bundle was already copied in, and this guide doesn't apply as written.
- `07_Alert_Service` already contains Anthony's own `.py` files. Compare them first, so you don't overwrite his work.

---

## STEP 1: Extract the zip

Right-click `IDS_2026-11-10_Alert_Service.zip` → **Extract All** (keep the default location in Downloads).

```powershell
$SRC = "$env:USERPROFILE\Downloads\IDS_2026-11-10_Alert_Service"
$DST = "$env:OneDrive\Distributed_Network_IDS_Project"
Test-Path "$SRC\07_Alert_Service\src\alert_service.py"   # must be True
```

Keep this window open for Steps 2–4.

---

## STEP 2: Back up the DB Manager file you're about to replace

```powershell
$BK = "$DST\10_Testing\Integration_Test_Results\2026-11-03_Core_Integration\baseline_code"
New-Item -ItemType Directory -Force $BK | Out-Null
Copy-Item "$DST\06_DB_Manager\src\db_manager_service.py" "$BK\db_manager_service.py"
Get-ChildItem $BK
```

---

## STEP 3: Copy the files in

```powershell
# Alert Service (Anthony)
New-Item -ItemType Directory -Force "$DST\07_Alert_Service\src" | Out-Null
Copy-Item "$SRC\07_Alert_Service\src\alert_service.py" "$DST\07_Alert_Service\src\" -Force
Copy-Item "$SRC\07_Alert_Service\requirements.txt","$SRC\07_Alert_Service\README_Alert_Service.txt" "$DST\07_Alert_Service\" -Force

# DB Manager (Lawson). The two SQLAlchemy files are NOT touched.
Copy-Item "$SRC\06_DB_Manager\src\db_manager_service.py" "$DST\06_DB_Manager\src\" -Force
Copy-Item "$SRC\06_DB_Manager\README_DB_Manager_v0.2_alerts_addition.txt" "$DST\06_DB_Manager\" -Force

# Tests + guide
New-Item -ItemType Directory -Force "$DST\10_Testing\Alert_Service_Tests" | Out-Null
Copy-Item "$SRC\10_Testing\Alert_Service_Tests\*" "$DST\10_Testing\Alert_Service_Tests\" -Force
Copy-Item "$SRC\09_Integration_and_Deployment\*.md" "$DST\09_Integration_and_Deployment\" -Force
```

---

## STEP 4: Create the Alert Service venv (one time)

```powershell
cd "$DST\07_Alert_Service"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import redis; print(redis.__version__)"   # expect 8.1.0
```

No new packages are needed for DB Manager.

---

## STEP 5: Standalone test (Redis + Alert Service only)

Working Rule 7: prove the component alone before integrating it.
**Make sure ML Service and DB Manager are NOT running.** Otherwise the fake `TST-9xx` events get sent to MySQL and fail the foreign key.

**5a. Start Redis**
```powershell
docker start ids-redis
docker exec -it ids-redis redis-cli PING        # PONG
```

**5b. Window A: start the Alert Service**
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\07_Alert_Service"
.\.venv\Scripts\python.exe src\alert_service.py
```
Expected:
```text
Connected to Redis.
Alert Service listening on 'detection.results'...
Alerts will be published to 'security.alerts'.
Press Ctrl+C to stop.
```

**5c. Window B: run the test** (it reuses the Alert venv, which already has redis)
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project"
.\07_Alert_Service\.venv\Scripts\python.exe 10_Testing\Alert_Service_Tests\test_alert_service_standalone.py
```
Expected ending:
```text
  [PASS] Exactly 2 alerts received (TST-901, TST-905)
  [PASS] NORMAL event TST-902 produced no alert
  [PASS] Malformed event TST-903 produced no alert
  [PASS] Alert has exactly the 4 contract fields
  [PASS] event_id / prediction / confidence copied unchanged
  [PASS] Alert timestamp is ISO format (DB Manager can parse it)

RESULT: PASS (6/6 checks)
Evidence saved to: ...\10_Testing\Alert_Service_Tests\2026-11-10_Alert_Standalone_Test_Output.txt
```
Window A should show 2× `SECURITY ALERT RAISED`, 1× `NO ALERT`, 2× `ALERT SERVICE ERROR`, and still be running.

📸 Screenshot both windows → `2026-11-10_Alert_Standalone_Test.png`

**Leave Window A running** for Step 6.

---

## STEP 6: Full integration (startup order matters)

> Redis Pub/Sub doesn't store messages. All subscribers must be up **before** `/simulate`.
> Order: MySQL → Redis → DB Manager → ML → Alert (already running) → Backend.

**6a. MySQL**
```powershell
Get-Service MySQL2610        # Running
```

**6b. Window C: DB Manager** (same as the runbook, but now 3 channels)
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\06_DB_Manager"
$secure = Read-Host "Enter your MySQL root password" -AsSecureString
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
.\.venv\Scripts\python.exe src\db_manager_service.py
```
Expected (**`security.alerts` must appear**):
```text
DB Manager listening on:
- network.events
- detection.results
- security.alerts
```

**6c. Window D: ML Service**
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\04_ML_Model"
.\.venv\Scripts\python.exe src\ml_service.py
```

**6d. Window A:** the Alert Service is already running from Step 5.

**6e. Window E: Backend**
```powershell
cd "$env:OneDrive\Distributed_Network_IDS_Project\05_Backend_API"
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```

**6f. Window B: pre-flight subscriber check** (proves every service is wired before you fire)
```powershell
docker exec -it ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts
```
Expected:
```text
network.events      2    (ML + DB Manager)
detection.results   2    (Alert Service + DB Manager)
security.alerts     1    (DB Manager)
```
If any number is lower, a service isn't running. Fix that before going on.

**6g. *(Optional, good for demos)* Window F: live alert listener**
```powershell
docker exec -it ids-redis redis-cli SUBSCRIBE security.alerts
```
(With this open, `security.alerts` will show 2 in step 6f. That's expected.)

---

## STEP 7: Trigger the simulation

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate     # published_count 5
```

**Expected console output**
| Window | Expect |
|---|---|
| D: ML | 5× `DETECTION COMPLETE` (EVT-003 = NORMAL) |
| A: Alert | 4× `SECURITY ALERT RAISED` (EVT-001, 002, 004, 005), each with `Subscribers that received it: 1` (or 2 if F is open); 1× `NO ALERT` for EVT-003 |
| C: DB Manager | 5× `NETWORK EVENT STORED`, 5× `DETECTION STORED`, 4× `ALERT STORED`, **0× `DB MANAGER ERROR`** |
| F: listener | 4 alert JSON messages |

First run shows `Action: INSERTED`. Repeat runs show `Action: UPDATED`. Both are valid.

📸 Screenshot windows A, C, D (and F) → `2026-11-10_Alert_Flow_Console.png`

---

## STEP 8: Verify in MySQL

**8a. Counts + alert rows**
```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT COUNT(*) AS network_event_count FROM network_event; SELECT COUNT(*) AS detection_count FROM detections; SELECT COUNT(*) AS alert_count FROM alerts; SELECT alert_id, event_id, prediction, confidence, alert_timestamp, received_at FROM alerts ORDER BY event_id;"
```
Expected:
```text
network_event_count = 5
detection_count     = 5
alert_count         = 4
A-001  EVT-001  ATTACK  0.82
A-002  EVT-002  ATTACK  1
A-004  EVT-004  ATTACK  1
A-005  EVT-005  ATTACK  0.6935
```

**8b. End-to-end trace: event → detection → alert (all 5 events in one view)**
```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "USE ds_ids_project; SELECT n.event_id, d.prediction, d.confidence, d.detection_timestamp, a.alert_id, a.alert_timestamp, a.received_at AS alert_received_at FROM network_event n JOIN detections d ON d.event_id = n.event_id LEFT JOIN alerts a ON a.event_id = n.event_id ORDER BY n.event_id;"
```
Pass criteria:
- EVT-002 has a row in all 3 tables: `ATTACK`, `1`, `A-002`
- EVT-003 has `alert_id = NULL` (NORMAL → no alert)
- for every alert, `alert_timestamp` ≥ `detection_timestamp`, and `received_at` ≥ `alert_timestamp` (dual timestamps)

📸 Screenshot both → `2026-11-10_Alert_MySQL_Counts.png`, `2026-11-10_Alert_EVT002_3Table_Trace.png`

---

## STEP 9 (optional, ~2 min): Failure-behaviour evidence

Shows the at-most-once limitation of Pub/Sub, which is a good point for the consistency-model slide.

1. `Ctrl+C` the DB Manager (Window C).
2. Run `Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate`.
3. Window A shows `Subscribers that received it: 0` and a `WARNING: no subscriber on security.alerts` line.
4. Restart DB Manager. The missed alerts are **not** replayed. Run `/simulate` again to store them.

📸 → `2026-11-10_Alert_No_Subscriber_Warning.png`

---

## STEP 10: Close out

1. Fill in `10_Testing\Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md`.
2. Move the screenshots to `10_Testing\Integration_Test_Results\2026-11-10_Alert_Integration\`.
3. **Anthony** reviews `alert_service.py` + README. **Lawson** reviews the `db_manager_service.py` diff, then merges the README addition into `README_DB_Manager.txt`.
4. Planner: tick all 3 items on *Build Alert Service* and all 4 on *Persist security alerts*. Mark *Complete full alert flow integration* complete only after the Step 8 trace passes on the team machine.

---

## Pattern justification (for the report/slides)

| Pattern | Where | Why here |
|---|---|---|
| **Publish/Subscribe** | `detection.results` is consumed by both the Alert Service and DB Manager | ML publishes once and doesn't know who listens. A consumer can be added without touching ML. |
| **Producer/Consumer** | Alert Service consumes `detection.results` and produces `security.alerts` | Alerting is decoupled from detection speed. A slow DB doesn't block ML. |
| **Microservices (single responsibility)** | Alert Service holds only the "is this an alert?" rule | The alert policy can change (e.g. adding a threshold later) without redeploying ML or touching MySQL. Alert Service has no DB credentials (least privilege). |
| **Consistency model** | `ALERTS` row appears milliseconds after `DETECTIONS` | **Eventual consistency** across services. Per-connection FIFO ordering in Redis guarantees the NETWORK_EVENT row exists before its ALERT, so the FK never fails. Delivery is **at-most-once** (Step 9). Idempotent upsert by `event_id` makes repeat runs safe. |
