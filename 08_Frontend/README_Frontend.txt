DISTRIBUTED NETWORK IDS
SENTINEL IDS DASHBOARD (React)
==============================
Owner: Lawson Pennel (lead)
Credits: UI design by Anthony Taayang; live-backend integration (JWT, REST, Circuit Breaker) by Saif
Version: 1.0 (2026-11-28). Dashboard test 11/11 PASS on the integration machine (2026-11-19).
Folder: 08_Frontend\ids-dashboard


1. PURPOSE
----------
Web UI for the security analyst (approved design, slides 3 and 6):
- sign in (real JWT from the Backend)
- run a traffic simulation (5 UNSW-NB15 demo records)
- Overview: summary cards, detection-activity chart, system status,
  recent detections, latest alerts
- Detections page (filter Attack / Normal, search); Security alerts page (search)
- System status page: Backend health and Circuit Breaker state (CLOSED / OPEN / HALF_OPEN)
All data is real and comes from the Backend. Nothing is simulated in the browser.
Data path: Browser -> Backend :8000 (JWT, Circuit Breaker) -> DB Manager REST :8001 -> MySQL.


2. DEPENDENCIES
---------------
Node.js LTS (includes npm). Pinned in package.json / package-lock.json:
  react 19.3.1, react-dom 19.3.1, recharts 2.15.0, lucide-react 0.468.0,
  vite 8.3.8, @vitejs/plugin-react 6.3.0
The Backend allows the dashboard origin via CORS (http://localhost:5173, http://127.0.0.1:5173).
Fonts load from Google Fonts when online; offline the UI uses the system sans-serif font.


3. HOW TO RUN
-------------
One time (downloads node_modules, about 1 minute):
  cd "$env:OneDrive\Distributed_Network_IDS_Project\08_Frontend\ids-dashboard"
  npm.cmd install
Every time (Backend 8000 and DB Manager API 8001 already running):
  npm.cmd run dev
Open http://localhost:5173 and sign in with a user created by 06_DB_Manager\src\create_user.py.
Use npm.cmd in PowerShell (plain "npm" is blocked by the script policy; it works in cmd.exe).
Optional: copy .env.example to .env to point at another Backend URL (VITE_API_URL).

Test: 10_Testing\Dashboard_Tests\2026-11-17_Dashboard_Test_Checklist_v0.2.md (11 manual steps)
Result: 10_Testing\Dashboard_Tests\2026-11-19_Dashboard_Test_Result_v0.1.md


4. INPUTS (Backend endpoints used)
----------------------------------
POST /auth/login -> JWT (kept in sessionStorage; cleared on sign-out or when the tab closes)
GET  /auth/me
POST /simulate
GET  /network_events, /detections, /alerts   (token required)
GET  /circuit-breaker/status                 (public)
Refresh: every 5 seconds (polling).


5. OUTPUTS (what the user sees)
-------------------------------
- Cards: network events, attacks detected, normal traffic, security alerts
- Chart: detections per minute (normal vs attacks), from detection_timestamp
- "DB LINK: CLOSED / OPEN" in the top bar and sidebar; red banner when data is
  unavailable (503) while the last known data stays visible
- Automatic return to sign-in on 401 (expired or invalid token)

Design choices:
- Polling every 5 s instead of websockets: simple, enough for demo volumes,
  keeps the Backend stateless REST.
- Token in sessionStorage, not localStorage: cleared when the tab closes.
- Counts and chart computed in the browser from the lists (fine for demo volumes).
- Fields from the earlier mock design that the system does not produce (IP addresses,
  attack types, severities, sensor nodes) were removed so no invented data is shown as real.


6. KNOWN LIMITATIONS
--------------------
- Development server only (npm run dev); no production build or hosting.
- No paging; all rows are shown.
- No user management screen; users are created with create_user.py.
- A Backend crash (HTTP 500) appears as "No response from the Backend"; check the Backend tab.
- Do not commit node_modules, dist or .env (.gitignore included).
