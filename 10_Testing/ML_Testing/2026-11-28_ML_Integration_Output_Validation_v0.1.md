# ML Integration Output Validation
**Date:** 2026-11-28 · **Planner task:** Validate ML integration outputs · **Component owner:** Anthony (review and sign off) · **Prepared by:** Saif
**Result:** PASS for output structure and model loading; accuracy findings recorded below.

**Sources used**
- Live run through Redis on 2026-11-19 at 09:41, from the end-to-end functional test
- `03_Data\Demo_Sample\demo_expected_results.csv`
- `04_ML_Model\...\model_metrics.txt`
- `04_ML_Model\src\ml_service.py`
- `Redis_Message_Contracts.txt`

## Planner checklist
| Item | Check | Result |
|---|---|---|
| Correct field structure | Every `detection.results` message has exactly `event_id`, `prediction`, `confidence`, `timestamp`, as in the contract. The DB Manager stored all 5 without error, and the Alert Service validated all 5 against its required fields. | PASS |
| Prediction / confidence valid | `prediction` is always `ATTACK` or `NORMAL`. `confidence` is the probability of the predicted class (`predict_proba`), between 0 and 1, rounded to 4 decimals. Seen values: 0.82, 1.0, 0.54, 1.0, 0.6935. | PASS |
| Model loads from final package | The service loads `04_ML_Model_deliverables\Model\ids_model.joblib` and prints `ML model loaded successfully. Expected features: 12` at every start. | PASS on the integration machine; repeat from the final ZIP during "Create and verify final ZIP" |

## Live predictions vs expected labels
| Event | Expected | Predicted | Confidence | Match |
|---|---|---|---|---|
| EVT-001 | NORMAL | ATTACK | 0.8200 | no (false alarm) |
| EVT-002 | ATTACK (Reconnaissance) | ATTACK | 1.0000 | yes |
| EVT-003 | NORMAL | NORMAL | 0.5400 | yes |
| EVT-004 | ATTACK (Backdoor) | ATTACK | 1.0000 | yes |
| EVT-005 | NORMAL | ATTACK | 0.6935 | no (false alarm) |

3 of 5 events match. Both mismatches are false alarms (normal traffic flagged as an attack), so 2 of the 4 alerts in the demo are false alarms.

The same predictions were produced on every run since 2026-11-03 (core integration test). This is expected: the model and input rows are fixed, so the results are deterministic.

## Consistency with the model's test-set metrics
| Metric (82,332 held-out records) | Value |
|---|---|
| Accuracy | 87.4% |
| Precision (attack) | 82.6% |
| Recall (attack) | 97.7% |
| False-alarm rate on normal traffic | 9,331 / 37,000 = 25.2% |

The demo errors match the model's known behaviour: high recall (few missed attacks), a high false-alarm rate. On the full 20-event demo file, 13 of 20 match (65%).

## Conclusion
- The ML Service is correctly integrated: right fields, valid values, correct model, deterministic output.
- The false alarms are a model limitation, not an integration defect.
- Per the locked decisions, no retraining. The limitation is documented in the architecture document (sections 5 and 7) and in the presentation.
- Possible mitigation (future work, contract change): a confidence threshold. The true attacks scored 1.00; the false alarms scored 0.82 and 0.69.

**Sign-off:** Anthony  date 11/28/2026
