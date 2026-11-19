# End-to-End Functional Test Result
**Test date:** 2026-11-19 · **Machine:** Saif's integration machine · **Run by:** Saif
**Result:** ☑ PASS ☐ FAIL
**Planner task:** Run complete end-to-end functional test, "Login → simulation → ML → persistence → attack alert → dashboard retrieval"

## System under test (all 7 components running)
| Tab | Component | Port / channel |
|---|---|---|
| — | MySQL (`MySQL2610`), Redis (`ids-redis`) | 3306 / 6379 |
| C | DB Manager subscriber | network.events, detection.results, security.alerts |
| D | ML Service (Random Forest, 12 features) | network.events → detection.results |
| A | Alert Service | detection.results → security.alerts |
| F | DB Manager REST API (Repository Pattern) | 8001 |
| E | Backend (JWT, Circuit Breaker, CORS) | 8000 |
| G | React dashboard | 5173 |

Pre-flight: Redis subscribers 2 / 2 / 1 · DB API health ok · breaker CLOSED.

## Flow verified (one run, 2026-11-19 ~09:41)
| Stage | Evidence | Result |
|---|---|---|
| **Login** | Dashboard sign-in as Saif → JWT (U-001); wrong password rejected | ✅ |
| **Simulation** | Run simulation → Backend `/simulate` (token) → 5 events on `network.events` | ✅ |
| **ML** | 5 detections: EVT-001 ATTACK 82%, EVT-002 ATTACK 100%, EVT-003 NORMAL 54%, EVT-004 ATTACK 100%, EVT-005 ATTACK 69.3% | ✅ |
| **Persistence** | NETWORK_EVENT 5 · DETECTIONS 5 · ALERTS 4, timestamped 09:41:45–47 | ✅ |
| **Attack alert** | A-001, A-002, A-004, A-005 raised for ATTACK only; none for EVT-003 | ✅ |
| **Dashboard retrieval** | Fresh rows shown via Backend → DB Manager REST → MySQL (auto-refresh 5 s) | ✅ |
| **Failure handling** | DB Manager API stopped → circuit OPEN, controlled banner, last data kept; restarted → CLOSED | ✅ |

## Component evidence this builds on
| Date | Record | Result |
|---|---|---|
| 2026-11-03 | `CORE_INTEGRATION_TEST_RESULT_2026-11-03.md` (events + detections) | PASS |
| 2026-11-10 | `2026-11-10_Alert_Integration_Test_Result_v0.1.md` | PASS |
| 2026-11-13 | `2026-11-13_DB_REST_Read_Test_Result_v0.1.md` | 12/12 |
| 2026-11-13 | `2026-11-13_Circuit_Breaker_Test_Result_v0.1.md` | 11/11 |
| 2026-11-17 | `2026-11-17_JWT_Test_Result_v0.1.md` (+ REST 12/12, breaker 10/10 with login) | 14/14 |
| 2026-11-19 | `2026-11-19_Dashboard_Test_Result_v0.1.md` | 11/11 |

## Course requirements demonstrated
- **Front-end UI:** React dashboard
- **≥ 2 back-end modules incl. ML:** Backend, ML Service, Alert Service, DB Manager
- **Database:** MySQL
- **Pub/Sub messaging:** Redis, 3 channels
- **REST between modules:** UI → Backend, Backend → DB Manager
- **Graduate requirements:**
  - failure handling: Circuit Breaker
  - security: JWT + bcrypt
- **Patterns:** Microservices · Pub/Sub · Producer/Consumer · Repository · eventual + transactional consistency

## Evidence
- Dashboard screenshots in `10_Testing\Dashboard_Tests\` (overview with 09:41 data, circuit OPEN, recovery)
- the PASS records listed above
