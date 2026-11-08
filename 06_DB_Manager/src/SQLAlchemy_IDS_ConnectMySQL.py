## Author: Lawson Pennel
## SQLAlchemy Connect File

import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


db_password = os.getenv("DB_PASSWORD")

if not db_password:
    raise RuntimeError(
        "DB_PASSWORD environment variable is not set."
    )


url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password=db_password,
    host="127.0.0.1",
    port=3306,
    database="ds_ids_project"
)

engine = create_engine(url)