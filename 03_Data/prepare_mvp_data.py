from pathlib import Path
import pandas as pd

# Run this script from a folder containing the two official prepared CSV files.
TRAIN_FILE = "UNSW_NB15_training-set.csv"
TEST_FILE = "UNSW_NB15_testing-set.csv"

FEATURES = [
    "sttl",
    "ct_state_ttl",
    "rate",
    "dload",
    "dttl",
    "sload",
    "sbytes",
    "dmean",
    "ct_srv_dst",
    "smean",
    "dbytes",
    "ct_dst_src_ltm",
]

base = Path(".")
processed = base / "Processed"
demo = base / "Demo_Sample"
processed.mkdir(exist_ok=True)
demo.mkdir(exist_ok=True)

train = pd.read_csv(base / TRAIN_FILE)
test = pd.read_csv(base / TEST_FILE)

# MVP training/testing files: selected numeric features + binary label only.
train_mvp = train[FEATURES + ["label"]].copy()
test_mvp = test[FEATURES + ["label"]].copy()

train_mvp.to_csv(processed / "UNSW_NB15_train_mvp.csv", index=False)
test_mvp.to_csv(processed / "UNSW_NB15_test_mvp.csv", index=False)

# Demo input: 10 Normal + 10 Attack records from the official test split.
# The attack group contains one example from each available attack category,
# plus one additional Generic record. Labels are kept OUT of the demo input.
normal = test[test["label"] == 0].head(10).copy()
attack_parts = []
attack_categories = [c for c in test.loc[test["label"] == 1, "attack_cat"].drop_duplicates().tolist()]
for category in attack_categories:
    attack_parts.append(test[(test["label"] == 1) & (test["attack_cat"] == category)].head(1))
attacks = pd.concat(attack_parts, ignore_index=False)
if len(attacks) < 10:
    used = set(attacks.index)
    extra = test[(test["label"] == 1) & (~test.index.isin(used))].head(10 - len(attacks))
    attacks = pd.concat([attacks, extra], ignore_index=False)
else:
    attacks = attacks.head(10)

# Interleave normal and attack examples for a clearer live demo.
rows = []
for i in range(10):
    rows.append(normal.iloc[[i]])
    rows.append(attacks.iloc[[i]])
demo_source = pd.concat(rows, ignore_index=True)
demo_source.insert(0, "event_id", [f"EVT-{i:03d}" for i in range(1, len(demo_source) + 1)])

demo_input = demo_source[["event_id"] + FEATURES].copy()
demo_expected = demo_source[["event_id", "label", "attack_cat"]].copy()
demo_expected = demo_expected.rename(columns={"label": "expected_label", "attack_cat": "source_attack_category"})
demo_expected["expected_class"] = demo_expected["expected_label"].map({0: "NORMAL", 1: "ATTACK"})
demo_expected = demo_expected[["event_id", "expected_label", "expected_class", "source_attack_category"]]

demo_input.to_csv(demo / "demo_network_events.csv", index=False)
demo_expected.to_csv(demo / "demo_expected_results.csv", index=False)

print("Created:")
print(processed / "UNSW_NB15_train_mvp.csv", train_mvp.shape)
print(processed / "UNSW_NB15_test_mvp.csv", test_mvp.shape)
print(demo / "demo_network_events.csv", demo_input.shape)
print(demo / "demo_expected_results.csv", demo_expected.shape)
