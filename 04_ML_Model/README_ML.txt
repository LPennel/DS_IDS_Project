DISTRIBUTED NETWORK IDS
ML MODEL AND ML SERVICE
=======================
Owner: Anthony Taayang
Version: 1.0 (2026-11-28). Draft prepared by Saif; Anthony to review.


1. PURPOSE
----------
Classify each network event as NORMAL or ATTACK.

Two parts:
- Model: Random Forest trained on UNSW-NB15, saved as ids_model.joblib
- ML Service (src\ml_service.py): subscribes to network.events, runs the model,
  publishes the result to detection.results


2. DEPENDENCIES
---------------
Python 3.12 or older (the pinned scikit-learn does not support newer Python).
Packages pinned in 04_ML_Model_deliverables\requirements.txt
(scikit-learn, pandas, joblib) plus redis==8.1.0.
Redis running on localhost:6379 (Docker container ids-redis).
Model file: 04_ML_Model_deliverables\Model\ids_model.joblib
No MySQL access. The ML Service never talks to the database.


3. HOW TO RUN
-------------
One-time setup (from 04_ML_Model):
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r ".\04_ML_Model_deliverables\requirements.txt"

Every start (before the Backend /simulate):
  .\.venv\Scripts\python.exe src\ml_service.py

Expected:
  ML model loaded successfully.
  Expected features: 12
  Connected to Redis.
  Listening on 'network.events'...

Load the model directly (outside the service):
  import joblib, pandas as pd
  model = joblib.load("Model/ids_model.joblib")
  model.predict(events[model.feature_names_in_])


4. INPUTS
---------
Redis channel network.events:
  {"event_id":"EVT-001","timestamp":"...","features":{...}}

The 12 features, in the fixed training order:
  sttl, ct_state_ttl, rate, dload, dttl, sload, sbytes, dmean,
  ct_srv_dst, smean, dbytes, ct_dst_src_ltm
All 12 must be present and numeric. The service builds the model input in
model.feature_names_in_ order, so the order of keys in the message does not matter.


5. OUTPUTS
----------
Redis channel detection.results:
  {"event_id":"EVT-001","prediction":"ATTACK","confidence":0.82,"timestamp":"..."}

prediction  ATTACK (label 1) or NORMAL (label 0)
confidence  Random Forest probability of the predicted class (average over 50 trees),
            rounded to 4 decimals. It is not a calibrated real-world probability.

Model (training, model_metrics.txt):
  Data: UNSW-NB15 official splits, 175,341 training / 82,332 test records
  RandomForestClassifier, 50 trees, random_state=42
  Test set: accuracy 87.4%, precision 82.6%, recall 97.7%, F1 0.895
  Confusion matrix (actual rows, predicted columns):
    Normal  27,669   9,331
    Attack   1,023  44,309

Integration results (5 demo events, live through Redis):
  EVT-001 ATTACK 0.82 (expected NORMAL)   EVT-002 ATTACK 1.00
  EVT-003 NORMAL 0.54                      EVT-004 ATTACK 1.00
  EVT-005 ATTACK 0.69 (expected NORMAL)
  Evidence: 10_Testing\ML_Tests\2026-11-28_ML_Integration_Output_Validation_v0.1.md


6. KNOWN LIMITATIONS
--------------------
- About 25% of normal traffic is flagged as an attack (9,331 of 37,000 in the test set).
  2 of the 5 demo events are false alarms. Recall is high (97.7%): few attacks are missed.
- Binary only; the attack category is not predicted.
- Trained on a lab dataset; not validated on real organisational traffic.
- One instance. Redis Pub/Sub would send every event to every instance, so
  scaling to several workers needs Redis Streams consumer groups.
- If the service is down when events are published, those events are not
  classified (Pub/Sub does not keep messages).
- An event with a missing feature is logged as ERROR PROCESSING EVENT and skipped.
