README:

MySQL Setup (As of October 27):
1. Install MySQL
2. Create, and note down local MySQL password
3. Setup Local Database
4. Name Local Database "ds_ids_project"

Package Dependencies: pip, MySQL, SQLAlchemy, PyMySQL

SQLAlchemy Connection: SQLAlchemy connects to the local database as shown in "SQLAlchemy_IDS_ConnectMySQL.py". 

Table Structure: 
Each table is structured to align with its Redis Message counterpart. 
Each table, with the exception of "users" has an additional timestamp column "received_at" which represents when the event is stored in the database.
All tables, with the exception of "users" is connected together by their "event_id" values.
The "users" table is independent from all other tables.
An overview of all tables and their connections can be seen in the IDS_ERD uploaded in "06_DB_Manager/database_design"

Testing: To test the database do the following steps:
1. Ensure a local databased named "ds_ids_project" exits in your local MySQL instance.
2. Run "SQLAlchemy_IDS_ConnectMySQL.py" located in 06_DB_Manager/src/
3. Run "SQLAlchemy_IDS_CreateTables.py" located in 06_DB_Manager/src/
4. Run "SQLAlchemy_IDS_Test.py" located in located in 06_DB_Manager/tests/
If everything is successful the following line will print: "('1', 'Test', 'test1', None)"