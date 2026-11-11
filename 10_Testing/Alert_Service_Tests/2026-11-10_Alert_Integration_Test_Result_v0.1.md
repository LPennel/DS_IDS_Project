# Alert Integration Test Result
**Test date:** ____________ · **Machine:** ____________ · **Run by:** ____________
**Result:** ☐ PASS ☐ FAIL

## Scope
`detection.results` → Alert Service → `security.alerts` → DB Manager → `ALERTS`, on top of the 2026-11-03 core baseline.

## Components under test
| Component | File | Owner |
|---|---|---|
| Alert Service | `07_Alert_Service\src\alert_service.py` | Anthony |
| DB Manager (alert persistence) | `06_DB_Manager\src\db_manager_service.py` | Lawson |

## A. Standalone test (Redis + Alert Service only)
| Check | Result |
|---|---|
| ATTACK forwarded (TST-901, TST-905) | ☐ |
| NORMAL not forwarded (TST-902) | ☐ |
| Missing field rejected (TST-903) | ☐ |
| Non-JSON rejected, service still alive | ☐ |
| Exactly 4 contract fields | ☐ |
| ISO timestamp | ☐ |
| **6/6 PASS** (`2026-11-10_Alert_Standalone_Test_Output.txt`) | ☐ |

## B. Integration test
| Check | Expected | Actual |
|---|---|---|
| PUBSUB NUMSUB before simulate | 2 / 2 / 1 | |
| `/simulate` published_count | 5 | |
| Alert Service: SECURITY ALERT RAISED | 4 | |
| Alert Service: NO ALERT | 1 (EVT-003) | |
| DB Manager: ALERT STORED | 4 | |
| DB Manager: DB MANAGER ERROR | 0 | |
| MySQL `network_event` count | 5 | |
| MySQL `detections` count | 5 | |
| MySQL `alerts` count | 4 | |
| EVT-002 in all 3 tables, A-002, ATTACK, 1 | yes | |
| EVT-003 alert_id | NULL | |
| alert_timestamp ≥ detection_timestamp; received_at ≥ alert_timestamp | yes | |

## C. Optional failure test
| Check | Result |
|---|---|
| DB Manager stopped → Alert Service prints "Subscribers that received it: 0" + WARNING | ☐ |

## Evidence files
- `2026-11-10_Alert_Standalone_Test.png`
- `2026-11-10_Alert_Standalone_Test_Output.txt`
- `2026-11-10_Alert_Flow_Console.png`
- `2026-11-10_Alert_MySQL_Counts.png`
- `2026-11-10_Alert_EVT002_3Table_Trace.png`
- `2026-11-10_Alert_No_Subscriber_Warning.png` (optional)

## Reviews
- [ ] Anthony reviewed `alert_service.py` and README
- [ ] Lawson reviewed the `db_manager_service.py` change and the README addition

## Notes / issues found
