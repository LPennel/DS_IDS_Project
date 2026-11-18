
README_Backend - addition (2026-11-17): JWT authentication
==========================================================
Owner: Saif Kidwai
Append this section to README_Backend.txt.

Purpose
-------
Only logged-in users can start simulations or read detections/alerts.
(Approved design, slide 10: JWT authentication + passwords stored as hashes.)

Files
-----
src/auth.py        password check (bcrypt), token creation/verification (PyJWT, HS256)
src/db_client.py   get_user(): fetches the user via DB Manager REST (/users/{username}),
                   through the Circuit Breaker
src/main.py        POST /auth/login, GET /auth/me; token required on /simulate,
                   /network_events, /detections, /alerts
06_DB_Manager/src/create_user.py   creates a user with a bcrypt-hashed password

Dependencies
------------
PyJWT==2.15.1, bcrypt==5.0.0 (05_Backend_API\requirements.txt)
bcrypt==5.0.0 (06_DB_Manager\requirements.txt, for create_user.py)

How to run
----------
JWT_SECRET must be set in the Backend window, or the Backend refuses to start:
  $env:JWT_SECRET = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 48 | ForEach-Object {[char]$_})
  .\.venv\Scripts\python.exe -m uvicorn src.main:app --reload
A new secret logs everyone out (old tokens become invalid). Never commit a real secret;
config files use JWT_SECRET=REPLACE_ME.

Inputs / outputs
----------------
POST /auth/login   {"username": "...", "password": "..."}
  200 -> {"access_token": "<JWT>", "token_type": "bearer", "expires_in": 3600}
  401 -> {"detail": "Invalid username or password"} (same for unknown user and wrong password)
Protected routes: header  Authorization: Bearer <JWT>
  missing/invalid/tampered token -> 401; expired -> 401 "Token expired, please log in again"
GET /auth/me -> {"username": "...", "user_id": "..."}
Public: GET /health, GET /circuit-breaker/status

Where and why (for the report)
------------------------------
WHERE: at the Backend, the single entry point used by the dashboard. Internal services
       (DB Manager API on 127.0.0.1:8001, Redis) are not exposed to users.
WHY JWT: stateless. The Backend verifies the signature and expiry on every request
       without a session table or a database call, which suits independent services.
PASSWORDS: stored only as bcrypt hashes (salted, slow by design). The plain password is
       never stored, logged or returned. The Backend fetches the hash through DB Manager
       REST, so the "Backend never queries MySQL" rule still holds.
LOGIN RESILIENCE: login goes through the Circuit Breaker. DB Manager down -> 503, no hang.
Same error for unknown user and wrong password, plus a dummy bcrypt check, so attackers
cannot discover valid usernames.

Test
----
10_Testing\JWT_Tests\test_jwt_auth.py (14 checks)

Known limitations
-----------------
- No refresh tokens. After 60 min the user logs in again.
- No roles/permissions: any valid user can use every protected route (MVP; complex IAM
  is out of scope per Working_Rules).
- No logout/blacklist. A token stays valid until it expires (rotate JWT_SECRET to revoke all).
- HTTP on localhost only; HTTPS would be required in a real deployment.
- No login rate limiting.
