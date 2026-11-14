## Process the Backend API communicates with to retrive data from the database
## Author - Lawson

from .SQLAlchemy_IDS_ConnectMySQL import engine
from sqlalchemy import text, VARCHAR
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List

T = TypeVar('T')


class BaseRepository(ABC, Generic[T]):
    def __init__(self, db_engine=engine):
        self.engine = db_engine

    @property
    @abstractmethod
    def table_name(self) ->str:
        ## Subclass defines table name
        pass

    def get_all(self) -> List[T]:
        sql = (f"SELECT * FROM {self.table_name}")
        with engine.connect() as connection:
            results = connection.execute(text(sql))
            return [dict(row) for row in results.mappings().all()]

"""
    def get_id(self, record_id: VARCHAR) -> Optional[T]:
        sql = (f"SELECT * FROM {self.table_name} WHERE event_id = :record_id")
        with engine.connect() as connection:
                results = connection.execute(text(sql), {"id": record_id}).mappings().first()
                if results:
                    return dict(results)
                else:
                    return None
"""


class DetectionsRepository(BaseRepository[dict]):
    @property
    def table_name(self) -> str:
        return "DETECTIONS"

class AlertsRepository(BaseRepository[dict]):
    @property
    def table_name(self) -> str:
        return "ALERTS"

class NetworkEventsRepository(BaseRepository[dict]):
    @property
    def table_name(self) -> str:
        return "NETWORK_EVENT"

detectionsRepo = DetectionsRepository(engine)                  
def get_detections(id: VARCHAR | None=None):
    if(id != None):
        return detectionsRepo.get_id(id)
    else:
        return detectionsRepo.get_all()

networkeventsRepo = NetworkEventsRepository(engine)   
def get_networkevents(id: VARCHAR | None=None):
    if(id != None):
        return networkeventsRepo.get_id(id)
    else:
        return networkeventsRepo.get_all()

alertsRepo = AlertsRepository(engine)   
def get_alerts(id: VARCHAR | None=None):
    if(id != None):
        return alertsRepo.get_id(id)
    else:
        return alertsRepo.get_all()