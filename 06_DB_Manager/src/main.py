from fastapi import FastAPI, HTTPException
from . import db_manager_retrieve

app = FastAPI(
    title="Distributed IDS DB_Manager API",
    version="0.1"
)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "dbmanager-api"
    }

@app.get("/network_events")
def retrieve_networkevents():
    networkevents = db_manager_retrieve.get_networkevents()

    return{
        "status": "completed",
        "events": networkevents
    }

@app.get("/detections")
def retrieve_detections():
    detections = db_manager_retrieve.get_detections()

    return{
        "status": "completed",
        "detections": detections
    }

@app.get("/alerts")
def retrieve_alerts():
    alerts = db_manager_retrieve.get_alerts()

    return{
        "status": "completed",
        "alerts": alerts
    }

# ADDED (Saif, for JWT login - Lawson to review)
# Internal endpoint: only the Backend calls it, to verify a login.
# It returns the bcrypt HASH, never a plain password.
@app.get("/users/{username}")
def retrieve_user(username: str):
    user = db_manager_retrieve.get_user(username)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return{
        "status": "completed",
        "user": user
    }
