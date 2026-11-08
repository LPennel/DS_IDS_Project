import json
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import redis


# Redis configuration
REDIS_HOST = "localhost"
REDIS_PORT = 6379

INPUT_CHANNEL = "network.events"
OUTPUT_CHANNEL = "detection.results"


# Locate saved model
PROJECT_DIR = Path(__file__).resolve().parents[1]

MODEL_FILE = (
    PROJECT_DIR
    / "04_ML_Model_deliverables"
    / "Model"
    / "ids_model.joblib"
)


# Load trained Random Forest model
model = joblib.load(MODEL_FILE)

print("ML model loaded successfully.")
print(f"Expected features: {model.n_features_in_}")


# Connect to Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)

redis_client.ping()

print("Connected to Redis.")


# Subscribe to network events
pubsub = redis_client.pubsub()
pubsub.subscribe(INPUT_CHANNEL)

print(f"Listening on '{INPUT_CHANNEL}'...")
print("Press Ctrl+C to stop.")


for message in pubsub.listen():

    if message["type"] != "message":
        continue

    try:
        event = json.loads(message["data"])

        event_id = event["event_id"]
        features = event["features"]

        # Build model input using the exact training feature order
        model_input = pd.DataFrame(
            [[features[name] for name in model.feature_names_in_]],
            columns=model.feature_names_in_
        )

        # Make prediction
        predicted_label = int(model.predict(model_input)[0])

        probabilities = model.predict_proba(model_input)[0]

        prediction = (
            "ATTACK"
            if predicted_label == 1
            else "NORMAL"
        )

        # Confidence = probability of predicted class
        confidence = float(probabilities[predicted_label])

        result = {
            "event_id": event_id,
            "prediction": prediction,
            "confidence": round(confidence, 4),
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        redis_client.publish(
            OUTPUT_CHANNEL,
            json.dumps(result)
        )

        print()
        print("DETECTION COMPLETE")
        print("------------------")
        print(f"Event: {event_id}")
        print(f"Prediction: {prediction}")
        print(f"Confidence: {confidence:.4f}")
        print(f"Published to: {OUTPUT_CHANNEL}")

    except Exception as exc:
        print()
        print("ERROR PROCESSING EVENT")
        print("----------------------")
        print(exc)