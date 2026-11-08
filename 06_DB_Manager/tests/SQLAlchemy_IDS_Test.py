## Author: Lawson Pennel
## SQLAlchemy Data Incertion and Query Test File

from sqlalchemy import insert, delete, update, text
from sqlalchemy.orm import sessionmaker

from SQLAlchemy_IDS_CreateTables import Users, NetworkEvent, Detections, Alerts
from SQLAlchemy_IDS_ConnectMySQL import engine


############### Insert, Update, Delete
Session = sessionmaker(bind=engine)
session = Session()

## Example Inert Statement for Users table
smtm1 = insert(Users).values(user_id=1, user_name = "Test", password_hash="test1")
## statment_var = insert(__tablename__).values(value1 = val1, value2 = val2, ...)

## Example Delete Statement for Users table
smtm2 = delete(Users).where(Users.user_id == 1)
## statment_var = delete(__tablename__).where(__tablename__.column_name == value)

## Example Update Statement for Users table
smtm3 = update(Users).where(Users.user_id == 1).values(user_name = "UpdatedTest")
## statment_var = update(__tablename__).where(__tablename__.column_name == value).values(value1 = val1, value2 = val2, ...)

## Execute desired statement
session.execute(smtm1)

## Commit executed statement/statements to the database
session.commit()
#################



################# Basic Queries

# write the SQL query inside the text() block
sql = text('SELECT * FROM Users WHERE Users.user_id = 1')

with engine.connect() as connection:
    results = connection.execute(sql)
    for row in results:
        print(row)