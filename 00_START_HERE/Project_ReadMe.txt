DISTRIBUTED NETWORK INTRUSION DETECTION AND ALERTING SYSTEM
Project ReadMe

Course
Programming Distributed Applications - Term Project

Team
- Saif Ahmad Kidwai
- Anthony Taayang
- Lawson

Internal Completion Target
November 20, 2026

Weekly Team Meeting
Every Tuesday

1. PROJECT GOAL
Build a working distributed application that uses machine learning to classify simulated network traffic as NORMAL or ATTACK, stores results in MySQL, and generates security alerts for suspicious traffic.

The project is intentionally scoped as an achievable MVP first. Optional enhancements will only be considered after the complete required workflow is working.

2. APPROVED HIGH-LEVEL ARCHITECTURE
- Frontend: React Web Dashboard
- Backend/API: Python + FastAPI
- Messaging: Redis Pub/Sub
- Redis channels:
  - network.events
  - detection.results
  - security.alerts
- ML Service: Python + scikit-learn
- Initial ML model: Random Forest
- Initial classification: NORMAL vs. ATTACK
- Dataset: UNSW-NB15 prepared training/testing data
- Alert Service: independent Python service
- DB Manager: Python + FastAPI + SQLAlchemy
- Database: MySQL
- Software design pattern: Repository Pattern in DB Manager
- Failure handling: Circuit Breaker on Backend -> DB Manager REST communication
- Security: JWT authentication + password hashing
- Development/deployment approach: local development first; Docker Compose during integration

3. SIMPLE EVENT FLOW
1. Backend publishes a simulated network event to Redis channel: network.events.
2. ML Service subscribes to network.events and classifies the event.
3. ML Service publishes prediction and confidence to detection.results.
4. DB Manager subscribes and stores event/detection data in MySQL.
5. Alert Service subscribes to detection.results.
6. If prediction = ATTACK, Alert Service publishes security.alerts.
7. DB Manager stores the alert in MySQL.
8. React Dashboard retrieves stored data through Backend -> Circuit Breaker -> DB Manager REST API.

4. MVP SCOPE
Must have:
- Working React dashboard
- FastAPI backend
- Redis Pub/Sub event flow
- ML service with binary classification
- Alert service
- DB Manager
- MySQL persistence
- REST communication
- Repository Pattern
- Circuit Breaker
- JWT authentication + hashed passwords
- Demonstrable communication, concurrency/coordination, and consistency behavior

Not part of MVP:
- Live packet capture
- Real enterprise network monitoring
- Automated attack blocking
- Deep learning
- Kubernetes
- Kafka
- Cloud deployment
- Complex role management
- Multi-class attack prediction

5. DATA SOURCE
UNSW-NB15 network intrusion detection dataset.
For the MVP, use the prepared training/testing CSV data and train a binary classifier: NORMAL vs. ATTACK.
The full raw dataset is not required for the class project.

6. WORKSTREAM OWNERSHIP - INITIAL
Saif
- Backend/API
- Redis integration foundation
- JWT authentication
- Circuit Breaker
- Integration/deployment coordination
- Final packaging and presentation coordination

Anthony
- ML notebook/model
- ML Service
- Alert Service
- ML testing/evaluation evidence

Lawson
- MySQL database
- DB Manager / SQLAlchemy Repository layer
- REST read endpoints
- Frontend support / dashboard workstream

All members
- Integration testing
- Documentation
- Final demo
- Final presentation review

7. WHERE TO SAVE WORK
Use the shared OneDrive project folder only.

Key folders:
00_START_HERE
- Read this first.
- Contains project summary and team working rules.

01_Project_Management
- Agile plan, meeting notes, decisions, action items.

02_Requirements_and_Design
- Architecture, interface contracts, design decisions.

03_Data
- Raw/processed/demo data and source documentation.

04_ML_Model
- Anthony's notebook, saved model, metrics, sample input.

05_Backend_API
- Saif's Backend/API work.

06_DB_Manager
- Lawson's DB Manager and MySQL work.

07_Alert_Service
- Alert service source and tests.

08_Frontend
- React dashboard.

09_Integration_and_Deployment
- Docker Compose, startup instructions, integrated environment.

10_Testing
- Unit/integration/security/failure-handling test evidence.

11_Documentation_and_Presentation
- Final presentation, screenshots, demo script, final report.

99_Final_Submission
- Final professor-facing package only. Do not use as a working folder.

8. IMPORTANT RULE
If a change affects another component, document it before coding against it.
Examples:
- Redis message field changes
- REST endpoint changes
- database schema changes
- ML input feature changes

The authoritative contracts will live under:
02_Requirements_and_Design/Interface_Contracts

9. DEFINITION OF DONE FOR THE PROJECT
The project is considered complete only when:
- The full event -> ML -> persistence -> alert -> dashboard flow works.
- Required distributed-system patterns can be demonstrated and explained.
- Security and Circuit Breaker behavior are working.
- A clean final submission package can be created from the repository.
- All team members understand how their component connects to the overall system.
