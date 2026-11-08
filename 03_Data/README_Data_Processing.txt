UNSW-NB15 MVP DATA PROCESSING
=============================

Goal
----
Keep the first working version of the project simple. The MVP performs binary
classification only:

0 = NORMAL
1 = ATTACK

Raw files
---------
Keep the original UNSW files unchanged in 03_Data/Raw.

MVP feature set
---------------
The processed files keep 12 numeric input features only:

1. sttl
2. ct_state_ttl
3. rate
4. dload
5. dttl
6. sload
7. sbytes
8. dmean
9. ct_srv_dst
10. smean
11. dbytes
12. ct_dst_src_ltm

Why this simplified set?
------------------------
- id is removed because it is only a row identifier.
- attack_cat is removed from model input because the MVP target is binary and
  using it would leak the answer to the model.
- label is retained only as the training/testing target.
- proto, service, and state are omitted from the MVP because they are text /
  categorical features and would require an encoding step.
- The remaining inputs are numeric, so a Random Forest can consume them
  directly without scaling or categorical encoding.
- A quick sanity-check Random Forest using these 12 fields retained useful
  binary-classification performance on the supplied official test split. This
  is an engineering simplification for the class MVP, not a claim that these
  are the theoretically optimal IDS features.

Files to place in 03_Data/Processed
-----------------------------------
UNSW_NB15_train_mvp.csv
    175,341 rows
    Columns: 12 MVP features + label
    Use: train the Random Forest.

UNSW_NB15_test_mvp.csv
    82,332 rows
    Columns: 12 MVP features + label
    Use: evaluate the trained model.

Files to place in 03_Data/Demo_Sample
-------------------------------------
demo_network_events.csv
    20 rows
    Columns: event_id + 12 MVP features
    NO label and NO attack_cat.
    Use: replay these rows as simulated incoming network events during the
    integrated application/demo.

demo_expected_results.csv
    20 rows
    Columns: event_id, expected_label, expected_class, source_attack_category
    Use: validation/reference only. Do not feed this file to the ML service.

Processing rules
----------------
1. Do not modify the files in Raw.
2. Do not normalize or standardize these 12 fields for the first Random Forest.
3. Do not add attack_cat to the model input.
4. Keep the exact feature names and order shown above in all services.
5. The ML service should accept only the 12 feature values plus an event_id.
6. If the MVP works early, categorical features can be added later as an
   enhancement, but they are intentionally excluded from the first build.
