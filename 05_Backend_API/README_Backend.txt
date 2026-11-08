DISTRIBUTED NETWORK IDS
BACKEND / API SERVICE

Purpose
-------
The Backend/API service provides the entry point into the
Distributed Network IDS application.

The current MVP Backend can:
1. Respond to a health check.
2. Read sample UNSW-NB15 network events.
3. Publish those events to Redis Pub/Sub.

Technology
----------
Python
FastAPI
Uvicorn
Redis Python client

Redis Channel
-------------
network.events

Demo Data
---------
03_Data\Demo_Sample\demo_network_events.csv

Install Dependencies
--------------------
From the 05_Backend_API folder:

python -m pip install -r requirements.txt

Start Redis
-----------
docker start ids-redis

Start Backend
-------------
From the 05_Backend_API folder:

.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload

Backend Address
---------------
http://127.0.0.1:8000

Health Check
------------
GET /health

PowerShell test:

Invoke-RestMethod http://127.0.0.1:8000/health

Expected result:

status = ok
service = backend-api

Run Traffic Simulation
----------------------
POST /simulate

PowerShell test:

Invoke-RestMethod -Method Post http://127.0.0.1:8000/simulate

Expected result:
- 5 demo network events are read.
- EVT-001 through EVT-005 are published.
- Redis channel used: network.events.

Current Integration Flow
------------------------
POST /simulate
      |
      v
FastAPI Backend
      |
      v
demo_network_events.csv
      |
      v
Redis Pub/Sub
network.events

Notes
-----
The current endpoint publishes five events intentionally so
integration testing remains easy to observe.

The Backend currently does not include the React frontend,
authentication, database reads, or circuit breaker. These
will be added after the first end-to-end integration path
is working.