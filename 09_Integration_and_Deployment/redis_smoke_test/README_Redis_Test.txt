DISTRIBUTED NETWORK IDS
REDIS PUB/SUB SMOKE TEST

Purpose
-------
This folder demonstrates that a Python publisher can send
simulated UNSW-NB15 network events through Redis Pub/Sub and
that an independent subscriber can receive them.

Redis Channel
-------------
network.events

Environment
-----------
Windows
Docker Desktop
Redis container: ids-redis
Python 3
redis Python library

Start Redis
-----------
docker start ids-redis

Verify Redis
------------
docker exec -it ids-redis redis-cli

Then run:

PING

Expected result:

PONG

Install Python Dependency
-------------------------
python -m pip install -r requirements.txt

Start Subscriber
----------------
.\.venv\Scripts\python.exe test_subscriber.py

Start Publisher
---------------
.\.venv\Scripts\python.exe publish_sample_events.py

Demo Data Source
----------------
03_Data\Demo_Sample\demo_network_events.csv

Expected Result
---------------
The publisher reads five sample UNSW-NB15 network events and
publishes them to the Redis channel:

network.events

The subscriber receives and prints the same five JSON events.

Project Role
------------
This smoke test proves the Redis Pub/Sub communication path.

In the final system:
- Backend/API publishes network.events
- ML Detection Service subscribes to network.events
- DB Manager also subscribes to network.events