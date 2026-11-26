README:

MySQL Setup:
1. Install MySQL
2. Create, and note down local MySQL password
3. Setup Local Database
4. Name Local Database "ds_ids_project"

SQLAlchemy Connection: SQLAlchemy connects to the local database as shown in "SQLAlchemy_IDS_ConnectMySQL.py". 

Table Structure: 
Each table is structured to align with its Redis Message counterpart. 
Each table, with the exception of "users" has an additional timestamp column "received_at" which represents when the event is stored in the database.
All tables, with the exception of "users" is connected together by their "event_id" values.
The "users" table is independent from all other tables.
An overview of all tables and their connections can be seen in the IDS_ERD uploaded in "06_DB_Manager/database_design"

create_user.py - Covers the creation and insertion of a user and their hashed password into the user table of the database

db_manager_retrieve.py - Contains the functions that retrieve data from the database. Each function is created according to the repository architecture in accordance with defined project guidelines.

db_manager_service.py - Allows for communication between the database and REDIS. The DB_Manager listens to all three REDIS channels and save an messages that pass through those channels. If the message is already save to the database but is passed through DB_Manager again then the entry in the database is updated accordingly.

main.py - Central script for the DB_REST API. Allows for the primary backend API to retrieve information from the database without a direct connection to it. Contains database endpoints to retrieve detections, alerts, network_events, and users, as well as an API health check.

SQLAlchemy_IDS_ConnectMySQL.py - Script which defines MySQL engine for SQLAlchemy allowing for database transactions.

SQLAlchemy_IDS_CreateTables.py - Creates the individual tables for the MySQL database. Defines different table columns, datatype of each row, table names, and indexes of each table.

README_DB_Manager - v0.2 addition (2026-11-10): security.alerts persistence
==========================================================================

What changed in src\db_manager_service.py
-----------------------------------------
1. New channel constant:      ALERT_CHANNEL = "security.alerts"
2. Import adds Alerts:        from SQLAlchemy_IDS_CreateTables import NetworkEvent, Detections, Alerts
3. Subscribes to 3 channels:  network.events, detection.results, security.alerts
4. New function save_alert(): same insert-or-update pattern as save_detection()
5. Dispatch loop:             elif channel == ALERT_CHANNEL: save_alert(data)

Nothing else changed. The logic of save_network_event() and
save_detection() is unchanged. No schema change: the ALERTS table already
exists in SQLAlchemy_IDS_CreateTables.py.

Mapping: security.alerts -> ALERTS
----------------------------------
alert_id         = "A-" + last 3 chars of event_id  (EVT-002 -> A-002)
event_id         = message event_id (FK to NETWORK_EVENT, UNIQUE)
prediction       = message prediction
confidence       = message confidence
alert_timestamp  = message timestamp (when Alert Service raised it)
received_at      = datetime.now() when DB Manager stored it

Dual timestamps: alert_timestamp is the producer's time and
received_at is the consumer's time. The gap between them shows
end-to-end delivery latency.

Repeat runs
-----------
First run: Action: INSERTED. Repeat runs: Action: UPDATED (one row per event_id).

Expected startup output
-----------------------
Connected to Redis.
Connected to MySQL through SQLAlchemy.
DB Manager listening on:
- network.events
- detection.results
- security.alerts
Press Ctrl+C to stop.

Why the foreign key does not fail
---------------------------------
ALERTS.event_id must already exist in NETWORK_EVENT. DB Manager uses a
single Redis connection for all three channels, and Redis delivers
messages to one connection in the order they were published. The
network.events message for EVT-002 is always published before the ML
result for EVT-002, which is always published before the alert. So
DB Manager always stores the event first.

Known limitations
-----------------
- alert_id uses event_id[-3:], like detection_id. Event IDs that are not
  in EVT-nnn form, or more than 999 events, would collide.
  This is acceptable for the 5-event demo and is the same limitation
  DETECTIONS already has.
- Not yet refactored to the Repository Pattern. That is a separate,
  Lawson-owned task. It is a locked design decision, so it still has to be done.