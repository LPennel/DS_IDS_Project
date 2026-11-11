## Process the Backend API communicates with to retrive data from the database
## Author - Lawson

from .SQLAlchemy_IDS_ConnectMySQL import engine
from sqlalchemy import text

def get_detections():
    sql = text(
        'SELECT * FROM Detections'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
    return [dict(row) for row in results.mappings().all()]

def get_networkevents():
    sql = text(
            'SELECT * FROM NETWORK_EVENT'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
    return [dict(row) for row in results.mappings().all()]

def get_alerts():
    sql = text(
            'SELECT * FROM ALERTS'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
    return [dict(row) for row in results.mappings().all()]