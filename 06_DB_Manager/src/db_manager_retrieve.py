## Process the Backend API communicates with to retrive data from the database
## Author - Lawson

from SQLAlchemy_IDS_ConnectMySQL import engine
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)
session = Session()


def get_detections():
    sql = text(
        'SELECT * FROM Detections'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
        detections = results.all()
    return detections

def get_networkevents():
    sql = text(
            'SELECT * FROM NETWORK_EVENT'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
        networkevents = results.all()
    return networkevents

def get_alerts():
    sql = text(
            'SELECT * FROM ALERTS'
    )
    with engine.connect() as connection:
        results = connection.execute(sql)
        alerts = results.all()
    return alerts