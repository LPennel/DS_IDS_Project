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
        with self.engine.connect() as connection:   # REVIEW (Saif): was "engine"; use the injected engine
            results = connection.execute(text(sql))
            return [dict(row) for row in results.mappings().all()]

    # REVIEW (Saif): get_id restored inside the class. It was commented out but
    # get_detections/get_alerts/get_networkevents still call it (AttributeError).
    # Also fixed the parameter name mismatch (:record_id vs {"id": ...}).
    def get_id(self, record_id: str) -> Optional[T]:
        sql = (f"SELECT * FROM {self.table_name} WHERE event_id = :record_id")
        with self.engine.connect() as connection:
            result = connection.execute(text(sql), {"record_id": record_id}).mappings().first()
            return dict(result) if result else None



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

# ADDED (Saif, for JWT login - Lawson to review)
class UsersRepository(BaseRepository[dict]):
    @property
    def table_name(self) -> str:
        return "USERS"

    def get_by_username(self, username: str) -> Optional[dict]:
        # Column names in USERS contain spaces ("User Name", "Password");
        # they are mapped to clean JSON names here so no other service
        # depends on that quirk.
        sql = (
            "SELECT user_id, `User Name` AS user_name, `Password` AS password_hash "
            f"FROM {self.table_name} WHERE `User Name` = :username"
        )
        with self.engine.connect() as connection:
            result = connection.execute(text(sql), {"username": username}).mappings().first()
            return dict(result) if result else None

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

# ADDED (Saif, for JWT login - Lawson to review)
usersRepo = UsersRepository(engine)
def get_user(username: str):
    return usersRepo.get_by_username(username)
