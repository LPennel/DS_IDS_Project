
Sentinel IDS Dashboard (React)
==============================
Owner: Lawson Pennel (lead)
Credits: UI design by Anthony Taayang · real-backend integration (JWT, REST, Circuit Breaker) by Saif
Version: 2026-11-17 (merged: Anthony's design + live Backend data; demo/mock mode removed)
Folder: 08_Frontend\ids-dashboard

Purpose
-------
Web UI for the security analyst (approved design, slides 3 and 6):
- sign in (real JWT from the Backend)
- run a traffic simulation (5 UNSW-NB15 demo records)
- Overview: summary cards, detection-activity chart, system status, recent detections, latest alerts
- Detections page (filter Attack/Normal, search), Security alerts page (search)
- System status page: Backend health + Circuit Breaker state (CLOSED / OPEN / HALF_OPEN)
All data is real and comes from the Backend. Nothing is simulated in the browser.
Data path: Browser -> Backend :8000 (JWT, Circuit Breaker) -> DB Manager REST :8001 -> MySQL.

Dependencies
------------
Node.js LTS (includes npm). Pinned in package.json / package-lock.json:
react 19.3.1, react-dom 19.3.1, recharts 2.15.0 (chart), lucide-react 0.468.0 (icons),
vite 8.3.8, @vitejs/plugin-react 6.3.0.
The Backend allows the dashboard origin via CORS (05_Backend_API\src\main.py:
http://localhost:5173 and http://127.0.0.1:5173).
Fonts load from Google Fonts when online; offline the UI falls back to the system sans-serif font.

How to run
----------
One time (downloads node_modules, ~1 min):
  cd "$env:OneDrive\Distributed_Network_IDS_Project\08_Frontend\ids-dashboard"
  npm.cmd install
Every time (Backend 8000 and DB Manager API 8001 must already be running):
  npm.cmd run dev
Open http://localhost:5173 and sign in with a user created by 06_DB_Manager\src\create_user.py.
("npm.cmd" avoids the Windows PowerShell script-policy error; plain "npm" works in cmd.exe.)
Optional: copy .env.example to .env to point at another Backend URL (VITE_API_URL).

Inputs (Backend endpoints used)
-------------------------------
POST /auth/login -> JWT (sessionStorage; cleared on sign-out or when the tab closes)
GET  /auth/me
POST /simulate
GET  /network_events, /detections, /alerts   (token required)
GET  /circuit-breaker/status                 (public)

Outputs (what the user sees)
----------------------------
- Cards: network events, attacks, normal, security alerts (counted from the real lists)
- Chart: detections per minute (normal vs attacks) from detection_timestamp
- "DB LINK: CLOSED/OPEN" in the top bar and sidebar; red banner when data is unavailable (503),
  last known data stays visible
- Automatic return to sign-in on 401 (expired or invalid token)

Design choices (for the report)
-------------------------------
- Polling every 5 s instead of websockets: simple, enough for demo volumes. The Backend stays
  stateless REST (matches the approved design).
- Token in sessionStorage (not localStorage): cleared when the tab closes.
- Counts and chart computed in the browser from the lists (fine for demo volumes; large data
  would need a /summary endpoint).
- Removed from the earlier mock design because the system has no such data: source/destination IPs,
  attack types, severities, alert status workflow, sensor nodes, stop-simulation.
  Showing them would present invented data as real.

Test
----
10_Testing\Dashboard_Tests\2026-11-17_Dashboard_Test_Checklist_v0.2.md (manual, 11 steps)
Tested in headless Chrome against the real Backend/DB API code: 13/13.

Known limitations
-----------------
- Development server only (npm run dev); no production hosting (not needed for the demo).
- No paging. All rows are shown (fine for demo data).
- No user management screen; users are created with create_user.py.
- A Backend crash (HTTP 500) appears as "No response from the Backend". Check Tab E.
- Do not commit node_modules or dist (.gitignore included).
