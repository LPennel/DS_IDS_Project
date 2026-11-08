## Author: Lawson Pennel
## SQLAlchemy Test File

from sqlalchemy import Column, Integer, Float, DateTime, Index, JSON, VARCHAR, ForeignKey
from sqlalchemy.orm import declarative_base
from SQLAlchemy_IDS_ConnectMySQL import engine

Base = declarative_base()

class Users(Base):
    __tablename__ = "USERS"
    __table_args__ = (
        Index("users_index", "user_id"),
    )

    user_id = Column(VARCHAR(10), primary_key=True, unique=True)
    user_name = Column("User Name", VARCHAR(50), unique=True)
    password_hash = Column("Password", VARCHAR(255))
    created_at = Column(DateTime)

class NetworkEvent(Base):
    __tablename__ = "NETWORK_EVENT"
    __table_args__ = (
    Index("networkevents_index", "event_id"),
    )
    event_id = Column(VARCHAR(10), primary_key=True,  unique=True)
    event_timestamp = Column(DateTime)
    received_at = Column(DateTime)
    features = Column(JSON)

class Alerts(Base):
    __tablename__ = "ALERTS"
    __table_args__ = (
        Index("alerts_index","event_id"),
    )

    alert_id = Column(VARCHAR(10), primary_key=True,  unique=True)
    event_id = Column(VARCHAR(10),ForeignKey("NETWORK_EVENT.event_id"),  unique=True)
    confidence = Column(Float)
    prediction = Column(VARCHAR(15))
    alert_timestamp = Column(DateTime)
    received_at = Column(DateTime)

class Detections(Base):
    __tablename__ = "DETECTIONS"
    __table_args__ = (
        Index("detections_index","event_id"),
    )

    detection_id = Column(VARCHAR(10), primary_key=True,  unique=True)
    event_id = Column(VARCHAR(10),ForeignKey("NETWORK_EVENT.event_id"),  unique=True)
    prediction = Column(VARCHAR(15))
    confidence = Column(Float)
    detection_timestamp = Column(DateTime)
    received_at = Column(DateTime)

Base.metadata.create_all(engine)

