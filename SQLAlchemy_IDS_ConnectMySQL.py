## Author: Lawson Pennel
## SQLAlchemy Connect File

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.ext.declarative import declarative_base

url = URL.create(
    drivername = "mysql+pymysql",
    username = "root",
    host = "127.0.0.1",
    port = 3306,
    database = "ds_ids_project"
)

engine = create_engine(url)
