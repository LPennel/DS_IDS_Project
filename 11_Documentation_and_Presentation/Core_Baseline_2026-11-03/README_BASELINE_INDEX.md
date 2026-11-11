# Distributed IDS Core Baseline - Index
**Baseline date:** 2026-11-03 · **Updated:** 2026-11-10 (alert milestone)

This folder captures the integrated baselines for the Distributed Network Intrusion Detection and Alerting System.

## Included files

1. `CORE_INTEGRATION_REPRODUCIBILITY_GUIDE.md`
   - Full setup guide for a teammate starting from a Windows machine.
   - Covers MySQL, Redis, Backend, ML, DB Manager, **Alert Service**, environment setup, and validation.

2. `CORE_INTEGRATION_RUNBOOK.md`
   - Short operational guide for every future test run.
   - Includes clean shutdown, startup order (5 tabs) and the mandatory pre-flight check.

3. `CORE_INTEGRATION_TEST_RESULT_2026-11-03.md`
   - Formal PASS record for milestone 1 (events + detections).

4. `10_Testing\Alert_Service_Tests\2026-11-10_Alert_Integration_Test_Result_v0.1.md`
   - Formal PASS record for milestone 2 (alerts).

5. `2026-11-10_Alert_Service_Integration_Guide_v0.1.md`
   - One-time install and first test of the Alert Service drop.

6. `CURRENT_DELIVERABLES_AND_PLANNER_STATUS.md`
   - Status as of 2026-11-03. **Superseded by Microsoft Planner** for current task status.

## Current proven flow

```text
FastAPI Backend
      |
      | publish: network.events
      v
Redis Pub/Sub
      |-----------------------> DB Manager -> NETWORK_EVENT
      v
ML Detection Service
      |
      | publish: detection.results
      v
Redis Pub/Sub
      |-----------------------> DB Manager -> DETECTIONS
      v
Alert Service (ATTACK only)
      |
      | publish: security.alerts
      v
Redis Pub/Sub
      |
      v
DB Manager -> ALERTS -> MySQL
```

## Current proven results (2026-11-10)

```text
network_event_count = 5
detection_count     = 5
alert_count         = 4
```

```text
EVT-001  ATTACK  0.82    A-001
EVT-002  ATTACK  1.00    A-002
EVT-003  NORMAL  0.54    (no alert)
EVT-004  ATTACK  1.00    A-004
EVT-005  ATTACK  0.6935  A-005
```

## Next functional milestone

```text
Dashboard
   |
   v
Backend --JWT--> Circuit Breaker --REST--> DB Manager API (Repository Pattern) --> MySQL
```

Owners:
- DB Manager REST read API + Repository Pattern: Lawson
- Backend REST client, Circuit Breaker, JWT: Saif
- React dashboard: team
