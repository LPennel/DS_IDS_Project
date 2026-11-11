# Distributed IDS Core Baseline - Index
**Baseline date:** 2026-11-03

This folder captures the first successful integrated baseline for the Distributed Network Intrusion Detection and Alerting System.

## Included files

1. `CORE_INTEGRATION_REPRODUCIBILITY_GUIDE.md`
   - Full setup guide for a teammate starting from a Windows machine.
   - Covers MySQL, Redis, Backend, ML, DB Manager, environment setup, and validation.

2. `CORE_INTEGRATION_RUNBOOK.md`
   - Short operational guide for every future test run.
   - Use this after the environment has already been set up once.

3. `CORE_INTEGRATION_TEST_RESULT_2026-11-03.md`
   - Formal PASS record for the current milestone.

4. `CURRENT_DELIVERABLES_AND_PLANNER_STATUS.md`
   - Current project status.
   - Tasks that can be marked complete.
   - Tasks that should be placed in progress.
   - Recommended immediate ownership for Saif, Anthony, and Lawson.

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
      |
      v
DB Manager -> DETECTIONS -> MySQL
```

## Current proven results

```text
network_event_count = 5
detection_count     = 5
```

```text
EVT-001  ATTACK  0.82
EVT-002  ATTACK  1.00
EVT-003  NORMAL  0.54
EVT-004  ATTACK  1.00
EVT-005  ATTACK  0.6935
```

## Next functional milestone

```text
detection.results
      |
      v
Alert Service
      |
      | if ATTACK
      v
security.alerts
      |
      v
DB Manager
      |
      v
ALERTS
```
