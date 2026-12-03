# Distributed Network Intrusion Detection and Alerting System
**CS512A Programming Distributed Applications, term project**
**Team:** Saif Ahmad Kidwai, Anthony Taayang, Lawson Pennel · **Presentation:** 2026-12-04

## What it is
A distributed system that classifies network traffic (UNSW-NB15 records) as NORMAL or ATTACK with a Random Forest model, raises security alerts for attacks, stores everything in MySQL, and shows it on a React dashboard.

```text
Dashboard --REST+JWT--> Backend --Redis Pub/Sub--> ML Service --> Alert Service
                           |                         \                |
                           |  REST + Circuit Breaker   \--> DB Manager <--/  --> MySQL
                           +------------------------> DB Manager REST API
```

## Read in this order
| # | File | What it gives you |
|---|---|---|
| 1 | `11_Documents and Presentation\2026-11-28_Architecture_and_Patterns_v1.0.md` | Architecture, system flow, every pattern with where / why / evidence, ML results, limitations |
| 2 | `11_Documents and Presentation\` presentation deck (.pptx) | Slides with presenter notes |
| 3 | `09_Integration_and_Deployment\CORE_INTEGRATION_REPRODUCIBILITY_GUIDE.md` | Set up a clean Windows machine from scratch |
| 4 | `09_Integration_and_Deployment\CORE_INTEGRATION_RUNBOOK.md` | Exact startup order, pre-flight check, demo, shutdown, troubleshooting |
| 5 | `10_Testing\` | Test scripts and PASS records |

## Folder map
| Folder | Contents | Owner |
|---|---|---|
| `02_Requirements_and_Design` | Redis message contracts, DB Manager REST contract | Team |
| `03_Data` | UNSW-NB15 prepared CSVs, 5-event demo sample | Saif |
| `04_ML_Model` | Model package, ML Service, `README_ML.txt` | Anthony |
| `05_Backend_API` | FastAPI Backend, JWT, Circuit Breaker, `README_Backend.txt` | Saif |
| `06_DB_Manager` | MySQL models, subscriber, REST API, Repository, `README_DB_Manager.txt` | Lawson |
| `07_Alert_Service` | Alert Service, `README_Alert_Service.txt` | Anthony |
| `08_Frontend` | React dashboard, `README_Frontend.txt` | Lawson |
| `09_Integration_and_Deployment` | Runbook, reproducibility guide | Saif |
| `10_Testing` | Tests and evidence | Team |
| `11_Documents and Presentation` | Architecture document, presentation | Team |

## Quick start (machine already set up)
Run each step in its own PowerShell window, in this order (details in the runbook):
1. MySQL service running; `docker start ids-redis`.
2. DB Manager subscriber: `06_DB_Manager`, set `DB_PASSWORD`, then `python src\db_manager_service.py`.
3. ML Service: `04_ML_Model`, `python src\ml_service.py`.
4. Alert Service: `07_Alert_Service`, `python src\alert_service.py`.
5. DB Manager REST API: `06_DB_Manager`, set `DB_PASSWORD`, then `python -m uvicorn src.main:app --port 8001`.
6. Backend: `05_Backend_API`, set `JWT_SECRET`, then `python -m uvicorn src.main:app`.
7. Dashboard: `08_Frontend\ids-dashboard`, `npm.cmd install` (first time only), then `npm.cmd run dev`.
8. Pre-flight: `docker exec ids-redis redis-cli PUBSUB NUMSUB network.events detection.results security.alerts` must read 2 / 2 / 1.
9. Open http://localhost:5173, sign in, click **Run simulation**. Expected: 5 events, 5 detections, 4 alerts.

## Secrets
No passwords or secrets are stored in this package. Set them per session:
- `DB_PASSWORD`: your local MySQL password
- `JWT_SECRET`: any random value (the runbook generates one)

Create a login user once with `06_DB_Manager\src\create_user.py`.
