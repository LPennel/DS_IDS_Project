
UNSW-NB15 MVP Intrusion Detection Model
=======================================

Purpose
-------
Classify network events as Normal (0) or Attack (1).

Model
-----
Random Forest classifier with 50 trees and random_state=42.

Input features
--------------
sttl
ct_state_ttl
rate
dload
dttl
sload
sbytes
dmean
ct_srv_dst
smean
dbytes
ct_dst_src_ltm

Target
------
label: 0 = Normal, 1 = Attack

Load the model
--------------
import joblib
import pandas as pd

model = joblib.load("Model/ids_model.joblib")
events = pd.read_csv("your_network_events.csv")
predictions = model.predict(events[['sttl', 'ct_state_ttl', 'rate', 'dload', 'dttl', 'sload', 'sbytes', 'dmean', 'ct_srv_dst', 'smean', 'dbytes', 'ct_dst_src_ltm']])

Important
---------
The model expects all 12 features to be present and numeric.
This is an MVP model. Validate its performance on representative
data before using it for live intrusion detection.


PREDICTION CONFIDENCE
=====================

The attack_confidence field represents the probability
that an event belongs to the ATTACK class, regardless
of the class predicted by the model.

The generic confidence field represents the probability
of the class actually predicted by the model.

Examples:

1. If the prediction is ATTACK:
   Attack probability = 0.82
   Prediction = ATTACK
   Confidence = 0.82

2. If the prediction is NORMAL:
   Normal probability = 0.54
   Attack probability = 0.46
   Prediction = NORMAL
   Confidence = 0.54

Therefore:
- attack_confidence always means ATTACK probability.
- confidence always means the probability of the predicted class.

This distinction will be maintained during integration
with the Redis messaging system and other project services.

