# Distributed Network Intrusion Detection and Alerting System
## Architecture, System Flow and Pattern Documentation

**Course:** CS512A Programming Distributed Applications, term project
**Team:** Saif Ahmad Kidwai, Anthony Taayang, Lawson Pennel
**Version:** v1.0 (2026-11-28), replaces v0.1 (2026-11-20)
**Planner task:** Finalize architecture/pattern documentation (compiled by Saif)

| Section | Written by | Reviewed by |
|---|---|---|
| 1-3 Requirements, architecture, system flow | Saif | team |
| 4.1-4.2 Microservices, REST | Saif | team |
| 4.3-4.4 Pub/Sub, Producer/Consumer | drafted by Saif from Anthony's components | Anthony |
| 4.5-4.6 Repository, consistency model | Lawson (expanded by Saif) | Lawson |
| 4.7-4.8 Circuit Breaker, JWT | Saif | team |
| 5 ML results | drafted by Saif from Anthony's metrics | Anthony |
| 6-9 Decisions, limitations, future work, contributions | Saif, inputs from each owner | each owner |
| 10 Demo script | Saif | team |

Every pattern section answers three questions: **where** the pattern is used, **why** it was chosen, and **what evidence** shows it working. The course asks for this directly ("Do not choose patterns just to name them - explain where and why they are used", course deck slide 16).

---

## 1. Requirement coverage

| Course requirement (course deck slides 2 and 16) | Our implementation | Evidence (`10_Testing`) |
|---|---|---|
| Front-end serving as UI | React dashboard "Sentinel IDS" (port 5173) | Dashboard test 11/11 (2026-11-19) |
| Back-end with at least 2 modules | Backend/API, ML Service, Alert Service, DB Manager | End-to-end functional test PASS (2026-11-19) |
| One ML/DL module | ML Service: Random Forest, 12 features, NORMAL / ATTACK | Core integration test (2026-11-03); section 5 |
| At least one database | MySQL `ds_ids_project`, 4 tables | DB REST read test 12/12 |
| Publish/Subscribe messaging | Redis Pub/Sub, 3 channels | Redis smoke test (2026-10-22); alert integration test (2026-11-10) |
| REST between modules | Dashboard to Backend; Backend to DB Manager | DB REST read test 12/12 |
| Architecture pattern | Microservices | section 4.1 |
| Communication patterns | REST + Redis Pub/Sub | sections 4.2, 4.3 |
| Concurrency and coordination | Producer/Consumer, Pub/Sub fan-out, database transactions | sections 4.4, 4.6 |
| Software design pattern | Repository | section 4.5 |
| Data consistency model | Transactional + eventual | section 4.6 |
| Failure handling (graduate) | Circuit Breaker | Circuit Breaker test 11/11 (2026-11-13) |
| Security (graduate) | JWT authentication + bcrypt password hashes | JWT test 14/14 (2026-11-17) |

---

## 2. Architecture overview

```text
                     Security analyst (browser)
                                |
                     REST + JWT |  synchronous
                                v
 React Dashboard (5173) --> Backend / API (FastAPI, 8000) --REST + Circuit Breaker--> DB Manager REST API (8001)
                                |                                                          |
                        publish |  asynchronous                               Repository   |  SQLAlchemy
                                v                                                          v
                     Redis  network.events  ----------------------------> DB Manager     MySQL
                                |                                         subscriber --> NETWORK_EVENT
                                v                                         (3 channels)   DETECTIONS
                        ML Service (Random Forest)                             ^         ALERTS
                                |                                              |         USERS
                     Redis  detection.results  --------------------------------|
                                |                                              |
                                v                                              |
                        Alert Service (ATTACK only)                            |
                                |                                              |
                     Redis  security.alerts  ----------------------------------
```

| Component | Owner | Technology | Talks to | Port / channel |
|---|---|---|---|---|
| React Dashboard | Lawson (lead), Anthony (design), Saif (integration) | React 19, Vite 8, Recharts | Backend (REST) | 5173 |
| Backend / API | Saif | FastAPI, PyJWT, bcrypt, requests, redis | Redis (publish), DB Manager (REST) | 8000 |
| ML Service | Anthony | scikit-learn Random Forest, pandas, redis | Redis | SUB `network.events`, PUB `detection.results` |
| Alert Service | Anthony | Python, redis | Redis | SUB `detection.results`, PUB `security.alerts` |
| DB Manager subscriber | Lawson | SQLAlchemy, PyMySQL, redis | Redis, MySQL | SUB all 3 channels |
| DB Manager REST API | Lawson | FastAPI, SQLAlchemy (Repository) | MySQL | 8001 |
| MySQL | Lawson | MySQL Server | - | 3306 |
| Redis | Saif | Redis in Docker (`ids-redis`) | - | 6379 |

Two rules shape the whole design:

1. **Writes are asynchronous (Redis), reads are synchronous (REST).** Detecting and storing events is a pipeline that should not make the user wait. Reading results is a question the user is waiting on, so it needs an immediate answer with a clear status.
2. **Only the DB Manager touches MySQL.** The Backend has no SQL and no database credentials. It asks the DB Manager over REST, including for the password hash at login.

---

## 3. System flow

### 3.1 Write path (asynchronous): one simulation run

| Step | What happens | Channel or call | Message fields |
|---|---|---|---|
| 1 | Analyst signs in; the dashboard keeps the JWT in session storage | `POST /auth/login` | username, password -> `access_token` |
| 2 | Analyst clicks **Run simulation** | `POST /simulate` (token required) | - |
| 3 | Backend reads 5 rows of UNSW-NB15 demo data and publishes one event per row | `network.events` | `event_id`, `timestamp`, `features` (12 values) |
| 4 | ML Service builds the 12 features in training order, predicts, and publishes the result | `detection.results` | `event_id`, `prediction`, `confidence`, `timestamp` |
| 5 | DB Manager receives the same event and result messages and stores them | `network.events`, `detection.results` | rows in `NETWORK_EVENT`, `DETECTIONS` |
| 6 | Alert Service checks each result; only `ATTACK` produces an alert | `security.alerts` | `event_id`, `prediction`, `confidence`, `timestamp` |
| 7 | DB Manager stores each alert | `security.alerts` | row in `ALERTS` |
| 8 | Dashboard polls every 5 s and shows the new rows | read path, 3.2 | - |

Result of the recorded run (2026-11-19, 09:41): 5 events, 5 detections, 4 alerts (EVT-001, 002, 004, 005); EVT-003 was classified NORMAL and raised no alert. The same `event_id` links one event across all three tables. Rows were stored between 09:41:45 and 09:41:47, within about 2 seconds of the click.

### 3.2 Read path (synchronous)

```text
Dashboard --GET /alerts + JWT--> Backend --Circuit Breaker--> GET /alerts on DB Manager API --Repository--> MySQL
```

If the DB Manager API is down, the Backend answers HTTP 503 immediately once the circuit is open, and the dashboard keeps showing the last data it received under a red banner.

### 3.3 Login path

```text
Dashboard --POST /auth/login--> Backend --Circuit Breaker, GET /users/{username}--> DB Manager --> USERS (bcrypt hash)
Backend verifies the password with bcrypt --> signs a JWT (HS256, 60 min) --> dashboard sends "Authorization: Bearer <token>"
```

---

## 4. Patterns: where, why, evidence

### 4.1 Microservices (distributed architecture)

**Where.** Four independently running processes, each with its own folder, Python virtual environment, pinned requirements file and README: Backend (`05_Backend_API`), ML Service (`04_ML_Model`), Alert Service (`07_Alert_Service`) and DB Manager (`06_DB_Manager`, subscriber + REST API). The dashboard (`08_Frontend`) runs as a fifth process.

**Why.**
- Each service has one job and one owner. With three people building in parallel, this let each of us develop and test a component without waiting for the others (Working Rule: "each component should be independently testable before integration").
- Services depend only on published contracts (`Redis_Message_Contracts.txt`, DB Manager REST contract v0.2), not on each other's code. A service can change internally without breaking the others.
- Failures are isolated. Stopping the DB Manager API does not stop detection: events are still classified and alerts still raised. Only the reads are affected, and the Circuit Breaker handles that.
- Heavy dependencies stay where they are needed. scikit-learn and the model file live only in the ML Service.

**Evidence.** Each service starts in its own terminal (runbook tabs C, D, A, E, F, G). The Alert Service passed its standalone test (6 checks) with no other service running.

**Trade-off we accepted.** More moving parts. Startup order matters, and a subscriber that is not running misses messages (section 6.1). We manage this with a fixed startup order and a mandatory pre-flight check (`PUBSUB NUMSUB` must read 2 / 2 / 1).

**Alternative considered.** A single FastAPI application doing everything. It would be simpler, but it would not be a distributed system, and one crash would stop everything.

### 4.2 REST (synchronous communication)

**Where.**
- Dashboard to Backend: `POST /auth/login`, `GET /auth/me`, `POST /simulate`, `GET /network_events`, `GET /detections`, `GET /alerts`, `GET /circuit-breaker/status`.
- Backend to DB Manager API: `GET /network_events`, `GET /detections`, `GET /alerts`, `GET /users/{username}`, `GET /health`.

**Why.**
- Reads are request/response by nature. The user is waiting for an answer, so a synchronous call with a status code fits better than a message.
- REST lets the DB Manager own the database behind a small interface. The Backend holds no SQL and no database password.
- Status codes carry meaning across services: 401 not signed in, 404 unknown user, 503 DB Manager unavailable.

**Evidence.** DB REST read test 12/12 (2026-11-13, repeated with login on 2026-11-17). A healthy read through Backend, DB Manager and MySQL takes 0.03-0.08 s.

### 4.3 Publish/Subscribe (asynchronous communication)

**Where.** Redis Pub/Sub with one channel per event type, as fixed in `Redis_Message_Contracts.txt`:

| Channel | Publisher | Subscribers |
|---|---|---|
| `network.events` | Backend | ML Service, DB Manager |
| `detection.results` | ML Service | Alert Service, DB Manager |
| `security.alerts` | Alert Service | DB Manager |

**Why.**
- **Fan-out.** One published message reaches every subscriber. The DB Manager stores each stage of the pipeline by listening to the same channels as ML and Alert, without the Backend or ML knowing it exists.
- **Loose coupling.** Publishers do not know who consumes their messages. Adding a consumer (for example, a second alert channel) needs no change to the publisher.
- **Non-blocking.** `/simulate` returns as soon as the 5 events are published. Classification and storage happen in the background.
- **Clear meaning.** A channel per event type makes each message's purpose obvious from where it arrives.

**Evidence.** Redis smoke test (2026-10-22); alert integration test (2026-11-10): 5 events, 5 detections, 4 alerts, each alert received by exactly 1 subscriber (the DB Manager).

**Limitation.** Pub/Sub is at-most-once: a message published while a subscriber is down is lost (section 6.1).

### 4.4 Producer/Consumer (concurrency and coordination)

**Where.** The pipeline is a chain of producers and consumers connected by Redis:
- Backend produces events; ML Service consumes them.
- ML Service produces detections; Alert Service and DB Manager consume them.
- Alert Service produces alerts; DB Manager consumes them.

Each service is its own process with its own Redis connection and runs at its own pace.

**Why.**
- Producers never wait for consumers. The Backend can publish a burst of events, and the ML Service works through them one at a time from its subscription.
- Redis decouples the speed of each stage. A slow stage delays its own output, not the stages before it.
- Coordination is by data, not by calls. The only thing services share is the `event_id`, which ties one event's messages together.

**Evidence.** In every integration run, the ML tab printed 5 `DETECTION COMPLETE`, the Alert tab 4 `SECURITY ALERT RAISED` and 1 `NO ALERT`, and the DB Manager tab stored 5 / 5 / 4, all from a single `/simulate` call.

**Limitation.** One instance of each consumer. Pub/Sub would send every message to every instance, so scaling the ML Service to several workers would need Redis Streams consumer groups (section 8).

### 4.5 Repository (software design pattern)

**Where.** `06_DB_Manager/src/db_manager_retrieve.py`, used by the DB Manager REST API (`06_DB_Manager/src/main.py`).
- `BaseRepository` (abstract) holds the shared data access: `get_all()` and `get_id(record_id)`, run on an injected SQLAlchemy engine.
- One subclass per table only names its table: `NetworkEventsRepository`, `DetectionsRepository`, `AlertsRepository`.
- `UsersRepository` adds `get_by_username()` for login and maps the table's column names (`User Name`, `Password`) to clean JSON names (`user_name`, `password_hash`).

**Why.**
- It puts a boundary between the API routes and the database. A route calls `get_alerts()`; it never contains SQL. If the storage changes, only the repository changes.
- Shared logic is written once. All three tables are read through the same two methods, so a fix applies to every table.
- The engine is passed in (`self.engine`), so a repository can be pointed at a test database.
- It enforces our rule that only the DB Manager touches MySQL: the repository is the only code that runs queries for reads.

**Evidence.** DB REST read test 12/12 with the repository in place (2026-11-13; re-run `2026-11-19_DB_REST_Read_Test_Output` in `10_Testing`). Login reads the user through `UsersRepository` (JWT test 14/14).

**Limitation.** Only "get all" and "get by id" are supported; there is no filtering, sorting or paging.

### 4.6 Consistency model: transactional + eventual

**Transactional (inside MySQL).**
- **Where:** `06_DB_Manager/src/db_manager_service.py`. Every save (`save_network_event`, `save_detection`, `save_alert`) runs in its own SQLAlchemy session: it commits once, and if anything fails it rolls back, so a half-written row is never left behind.
- **Where (schema):** `event_id` is the primary key of `NETWORK_EVENT` and a unique foreign key in `DETECTIONS` and `ALERTS` (ERD, `06_DB_Manager/database_design`). The database itself refuses a detection or alert for an event that does not exist, and refuses a second row for the same event.
- **Where (idempotent writes):** each save is insert-or-update by `event_id`. Re-running the simulation updates the existing rows instead of duplicating them (log shows `Action: UPDATED`).
- **Why:** the database is the system's durable record. Security data that is incomplete or duplicated would mislead the analyst, so each individual write must be all-or-nothing and unique per event.
- **Evidence:** database integrity validation ("Integrity-Test-Image1", Lawson): repeated runs keep one row per event, and every detection and alert links to an existing event.

**Eventual (across services).**
- **Where:** in the asynchronous pipeline between the services (section 3.1). One event's three rows arrive through three different channels at slightly different times: first the event, then the detection, then the alert.
- **What that means:** for a short window, MySQL can hold an event with no detection yet, or a detection with no alert yet, and a dashboard poll in that window shows a partial picture. No service waits for the others to finish.
- **Why that is acceptable:** the data converges in about 2 seconds (09:41:45 to 09:41:47 in the recorded run), and the dashboard refreshes every 5 seconds. For a monitoring dashboard, a 2-second delay costs nothing, while making the pipeline wait for every stage would couple all services together.
- **Why ordering still holds:** the DB Manager uses one Redis connection for all three channels, and Redis delivers messages on one connection in the order they were published. An event is always published before its result, and a result before its alert, so the event row always exists before its detection and alert are written. The foreign keys never fail in normal operation.
- **Evidence:** end-to-end functional test (2026-11-19) and alert integration test (2026-11-10): stored timestamps follow `event_timestamp <= detection_timestamp <= alert_timestamp <= received_at`.

### 4.7 Circuit Breaker (failure handling, graduate requirement)

**Where.** In the Backend, around every call to the DB Manager API. All such calls go through one function, `db_client.get_from_db_manager()`, so no call can bypass the breaker. Code: `05_Backend_API/src/circuit_breaker.py`, `db_client.py`.

| State | Behaviour | Next state |
|---|---|---|
| CLOSED | Calls go through, 5 s timeout | 3 consecutive failures -> OPEN |
| OPEN | No network call; immediate HTTP 503 with a reason | after 15 s -> HALF_OPEN |
| HALF_OPEN | Exactly one trial call | success -> CLOSED; failure -> OPEN |

A failure is a connection error, a timeout or an HTTP 5xx. A 4xx (for example 404 for an unknown user) counts as success, because the service answered. The breaker's state is protected by a lock because FastAPI serves requests concurrently.

**Why here.** The DB Manager API is the Backend's only synchronous dependency, and the dashboard calls it every 5 seconds. Without the breaker, every poll waits for a timeout while the DB Manager is down, and requests pile up. The breaker turns that into a fast, explained 503 and gives the DB Manager room to recover.

**Why not just retry.** Retrying a service that is down adds load and makes the user wait longer. The breaker stops calling and tests recovery with a single request.

**Evidence (2026-11-13, 11/11 checks PASS).**

| DB Manager API down | Without breaker | With breaker |
|---|---|---|
| Response | unhandled HTTP 500 | controlled HTTP 503 with a reason |
| Time per call | about 4.1 s, every call | 3 real failures, then 0.00-0.02 s |
| Recovery | manual | automatic: one trial call after 15 s, then CLOSED |

The Backend log showed `CLOSED -> OPEN -> HALF_OPEN -> CLOSED`. On the dashboard, the top bar shows `DB LINK: OPEN` with a red banner and the last data stays on screen (dashboard test 11/11). After the `localhost` to `127.0.0.1` change, a real failing call takes about 2 s instead of 4 s.

### 4.8 JWT authentication and password hashing (security, graduate requirement)

**Where.** At the Backend, the only entry point the dashboard uses. Every route except `/health` and `/circuit-breaker/status` requires `Authorization: Bearer <token>`. The DB Manager API (127.0.0.1:8001) and Redis are not exposed to users.

**How it works.** Login: the Backend fetches the user's bcrypt hash from the DB Manager over REST, checks the password with bcrypt, and signs a JWT (HS256) containing `sub`, `user_id`, `iat` and `exp` (60 minutes). The signing secret `JWT_SECRET` is read only from an environment variable and generated randomly for each session; it is never written to code or files.

**Why JWT.** It is stateless. Each request is verified from the token's signature and expiry alone, with no session table and no database call. That suits independent services: any instance of the Backend can verify a token without shared session state.

**Why bcrypt.** Salted and deliberately slow, so a leaked `USERS` table does not reveal passwords.

**Design details.**
- Unknown user and wrong password return the same error, and a dummy bcrypt check makes both take the same time, so valid usernames cannot be discovered.
- Login goes through the Circuit Breaker: if the DB Manager is down, login fails fast with 503 instead of hanging.
- The rule "Backend never queries MySQL" holds for login as well.

**Evidence (2026-11-17, 14/14 checks PASS).** No token -> 401 on every protected route; wrong password and unknown user -> 401 with the same message; valid login -> token valid for 3600 s; tampered or garbage token -> 401; full flow with login passed.

---

## 5. ML results

**Data.** UNSW-NB15 (UNSW Canberra Cyber Range Lab), official prepared splits: 175,341 training records and 82,332 test records. Binary target: 0 = Normal, 1 = Attack.

**Model.** Random Forest, 50 trees, `random_state=42`, 12 input features in fixed order: `sttl, ct_state_ttl, rate, dload, dttl, sload, sbytes, dmean, ct_srv_dst, smean, dbytes, ct_dst_src_ltm`.

**Held-out test set** (`model_metrics.txt`):

| Metric | Value |
|---|---|
| Accuracy | 87.4% |
| Precision (attack) | 82.6% |
| Recall (attack) | 97.7% |
| F1-score | 0.895 |

| | Predicted Normal | Predicted Attack |
|---|---|---|
| **Actual Normal** (37,000) | 27,669 | 9,331 (false alarms) |
| **Actual Attack** (45,332) | 1,023 (missed) | 44,309 |

**What this means.** The model misses very few attacks (1,023 of 45,332, about 2.3%) but raises false alarms on about 25% of normal traffic (9,331 of 37,000). For an intrusion detection system this is the safer direction: a missed attack is more costly than an alert an analyst can dismiss. It is still the model's main weakness.

**Integration output** (live run through Redis, 2026-11-19), compared with `demo_expected_results.csv`:

| Event | Expected | Predicted | Confidence | Result |
|---|---|---|---|---|
| EVT-001 | NORMAL | ATTACK | 0.82 | false alarm |
| EVT-002 | ATTACK (Reconnaissance) | ATTACK | 1.00 | correct |
| EVT-003 | NORMAL | NORMAL | 0.54 | correct |
| EVT-004 | ATTACK (Backdoor) | ATTACK | 1.00 | correct |
| EVT-005 | NORMAL | ATTACK | 0.69 | false alarm |

3 of 5 demo events are classified correctly; both errors are false alarms, which matches the model's test-set behaviour. On the 20-event demo file, 13 of 20 match (65%), lower than the 87.4% test-set accuracy because the demo sample is small and half normal, while the test set is 55% attacks. The two true attacks score 1.00 confidence and the two false alarms score lower (0.82, 0.69), so a confidence threshold could cut false alarms; that would be a contract change and is listed as future work.

**Output structure.** Every `detection.results` message carries exactly `event_id`, `prediction` (ATTACK or NORMAL), `confidence` (probability of the predicted class, between 0 and 1, 4 decimals) and an ISO timestamp, as in the message contract. The service prints `ML model loaded successfully. Expected features: 12` at every start.

---

## 6. Design decisions

### 6.1 Redis Pub/Sub instead of Redis Streams

The approved design is not fully consistent here. Slides 6 and 14 list Redis Streams ("messages are retained until processed"); slides 4, 5, 9 and 11 show Redis Pub/Sub, and Pub/Sub is what we built and fixed in the message contracts.

- **What we accept.** Pub/Sub is at-most-once: a message published while a subscriber is down is lost. Approved slide 5 already states this: "Redis Pub/Sub messages are transient. For this class project, MySQL is the durable record."
- **How we contain it.**
  1. Fixed startup order: subscribers start before the Backend.
  2. Mandatory pre-flight check before every simulation: `PUBSUB NUMSUB` must read 2 / 2 / 1.
  3. MySQL is the durable record.
  4. Writes are idempotent by `event_id`, so a run can simply be repeated.
- **We saw the risk happen.** During testing, alerts were 0 when the Alert Service was not running at the moment of `/simulate`. That is why the pre-flight check exists.
- **What Streams would add.** Messages kept until acknowledged, consumer groups and replay after a restart (at-least-once delivery). This is the first item in future work.

> Saif to confirm before the dry run: the reason the team settled on Pub/Sub. Replace this note with the real reason.

### 6.2 Other decisions

| Decision | Choice | Why |
|---|---|---|
| Classification | Binary NORMAL / ATTACK | lower ML complexity; enough to drive alerts |
| Model | Random Forest, 50 trees | strong baseline for tabular data; gives a probability for `confidence` |
| Data | prepared UNSW-NB15 CSVs, 5-row demo replay | live packet capture is out of scope |
| Alert rule | alert if and only if `prediction == ATTACK`, no threshold | simple, matches the contract; threshold is future work |
| Dashboard refresh | polling every 5 s | simple, enough for demo volumes, keeps the Backend stateless REST |
| Deployment | local processes, Redis in Docker | lowest risk for a class demo |

---

## 7. Limitations

| Component | Limitation | Owner |
|---|---|---|
| Messaging | Pub/Sub is at-most-once; a subscriber that is down misses messages | Saif / Anthony |
| Backend | Circuit Breaker state is in memory per process; a restart resets it | Saif |
| Backend | JWT: no refresh tokens, no server-side logout, no roles | Saif |
| Backend | HTTP on localhost only; HTTPS needed outside a demo; no login rate limiting | Saif |
| Backend | `/simulate` replays a fixed 5-row demo sample | Saif |
| ML | about 25% false alarms on normal traffic; 2 of 5 demo events are false alarms | Anthony |
| ML | binary only; no attack category | Anthony |
| Alert | console and database only; no email or SMS; single instance | Anthony |
| DB Manager | reads support only "get all" and "get by id"; no filtering or paging | Lawson |
| DB Manager | `detection_id` / `alert_id` built from the last 3 characters of `event_id`; more than 999 events would collide | Lawson |
| DB Manager | `USERS` column names (`User Name`, `Password`) differ from the ERD; mapped in `UsersRepository` | Lawson |
| Frontend | development server only; no paging; no user management screen | Lawson |
| Deployment | runs on one Windows machine; Docker Compose for the full stack not completed (Redis only) | Saif |

---

## 8. Future work

1. Redis Streams with consumer groups: at-least-once delivery, replay after a restart, several ML workers.
2. Confidence threshold for alerts, to reduce false alarms (contract change).
3. Multi-class prediction (attack category).
4. Roles (analyst / admin), refresh tokens, HTTPS, login rate limiting.
5. Filtering and paging in the DB Manager API and dashboard.
6. Docker Compose for the whole stack, then cloud deployment.

---

## 9. Team contributions

**Saif Ahmad Kidwai.**
- Backend/API (FastAPI): simulation, publishing to Redis, read routes
- Redis setup and message contracts
- Circuit Breaker and JWT authentication
- integration of all services on the integration machine
- integration of the React dashboard with the live Backend
- runbook and reproducibility guide
- integration, Circuit Breaker, JWT and end-to-end test evidence
- documentation compilation

**Anthony Taayang.**
- UNSW-NB15 Random Forest model: training, metrics, saved model package
- ML Service
- Alert Service
- original dashboard design
- ML evaluation evidence
- final presentation deck

**Lawson Pennel.**
- MySQL schema and ERD
- SQLAlchemy foundation
- DB Manager subscriber and REST read API
- Repository Pattern refactor
- database integrity validation
- dashboard lead
- GitHub repository upkeep

*(Each member checks and edits their own paragraph.)*

---

## 10. Demo script (about 6 minutes, inside the presentation)

**15 minutes before.**
- Start all services in runbook order.
- Pre-flight: both health checks `ok`, breaker `CLOSED`, `PUBSUB NUMSUB` 2 / 2 / 1.
- Dashboard open and signed out.
- Backup screenshots open in a second window.

| # | Presenter | Action | Point to make |
|---|---|---|---|
| 1 | Saif | Sign in at http://localhost:5173 | JWT; password checked against a bcrypt hash via the DB Manager |
| 2 | Saif | Click **Run simulation** | Backend publishes 5 events to `network.events` and returns immediately |
| 3 | Anthony | Show ML tab (D) and Alert tab (A) | Pub/Sub fan-out, producer/consumer; 5 detections, 4 alerts, EVT-003 no alert |
| 4 | Lawson | Show DB Manager tab (C), then Detections and Security alerts pages | Repository; 5 / 5 / 4 stored; eventual consistency (rows appear within about 2 s) |
| 5 | Saif | Stop Tab F with Ctrl+C, wait about 20 s | Circuit Breaker: red banner, `DB LINK: OPEN`, last data kept |
| 6 | Saif | Restart Tab F | HALF_OPEN -> CLOSED within about 15-20 s; banner clears |
| 7 | Saif | Sign out | protected API not usable without a token |

**Fallbacks.**
- Alerts = 0: the pre-flight check was skipped. Start the missing service and run again.
- "Session expired": the Backend was restarted and has a new secret. Sign in again.
- A terminal stops printing: press Esc (QuickEdit mode).
- Anything else not fixed in 1 minute: switch to the backup screenshots.

---

## 11. Evidence index (`10_Testing`)

| Date | Record | Result |
|---|---|---|
| 2026-10-22 | Redis Pub/Sub smoke test | PASS |
| 2026-11-03 | `CORE_INTEGRATION_TEST_RESULT_2026-11-03.md` | PASS |
| 2026-11-10 | `Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md` | PASS (5 / 5 / 4) |
| 2026-11-13 | `DB_REST_Tests\2026-11-13_DB_REST_Read_Test_Result_v0.1.md` | 12/12 |
| 2026-11-13 | `Circuit_Breaker_Tests\2026-11-13_Circuit_Breaker_Test_Result_v0.1.md` | 11/11 |
| 2026-11-17 | `JWT_Tests\2026-11-17_JWT_Test_Result_v0.1.md` | 14/14 |
| 2026-11-19 | `Dashboard_Tests\2026-11-19_Dashboard_Test_Result_v0.1.md` | 11/11 |
| 2026-11-19 | `Integration_Test_Results\2026-11-19_End_to_End\2026-11-19_End_to_End_Functional_Test_Result_v0.1.md` | PASS |
| 2026-11-19 | `2026-11-19_DB_REST_Read_Test_Output` (Lawson) | 12/12 |
| 2026-11 | Database integrity validation, `Integrity-Test-Image1` (Lawson) | PASS |
| 2026-11-28 | `ML_Tests\2026-11-28_ML_Integration_Output_Validation_v0.1.md` | PASS (structure); 3/5 demo matches |
