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
        "detections": networkevents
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
        "detections": alerts
    }