# Dashboard Test Result (Sentinel IDS)
**Test date:** 2026-11-19 · **Machine:** Saif's integration machine (Windows, Edge) · **Run by:** Saif
**Result:** ☑ PASS ☐ FAIL · **Checklist:** `2026-11-17_Dashboard_Test_Checklist_v0.2.md` (11/11)
**Requirement:** Course "front-end serving as UI" + REST for inter-module communication; approved design slides 3, 6, 7 (step 8) and 10.

## Component
| Item | Detail |
|---|---|
| Folder | `08_Frontend\ids-dashboard` (React 19.3.1, Vite 8.3.8, recharts 2.15.0, lucide-react 0.468.0) |
| Owner | Lawson (lead) · design by Anthony · real-backend integration by Saif |
| Backend change | CORS in `05_Backend_API\src\main.py`: only `localhost:5173` / `127.0.0.1:5173`, GET/POST, `Authorization` + `Content-Type` headers |
| Data path | Browser → Backend :8000 (JWT, Circuit Breaker) → DB Manager REST :8001 → MySQL. Nothing is mocked. |

## Setup on the integration machine
- Node.js v26.13.1 installed. `npm.ps1` is blocked by the PowerShell script policy, so `npm.cmd` is used.
- `npm.cmd install`: 61 packages, **0 vulnerabilities**; versions match the pins.
- The browser renamed two dot-files on download (`.gitignore` → `download`, `.env.example` → `env.example`); both were renamed back by hand.
- Anthony's earlier mock-data version archived to `10_Testing\Dashboard_Tests\baseline_code\anthony_demo_frontend`.

## Results
| # | Check | Result |
|---|---|---|
| 1–3 | Sign-in page; wrong password rejected; valid sign-in as Saif (U-001), **DB LINK: CLOSED** | ✅ |
| 4 | Cards match MySQL: 5 events / 4 attacks / 1 normal / 4 alerts | ✅ |
| 5–6 | Run simulation → "Published 5 UNSW-NB15 demo events"; detections and alerts stamped **2026-11-19 09:41:45–47**; chart bar for 09:41 | ✅ |
| 7 | Detections: Attack filter hides EVT-003; search EVT-003 → NORMAL 54.0% | ✅ |
| 8 | Alerts: search A-002 → A-002 / EVT-002 / ATTACK / 100.0% | ✅ |
| 9 | DB Manager API stopped → red banner "circuit OPEN, retry in 4.2 s", **DB LINK: OPEN**, last data kept (09:50:08) | ✅ |
| 10 | DB Manager API restarted → **DB LINK: CLOSED**, banner gone | ✅ |
| 11 | Sign out → "You have signed out." | ✅ |

Pre-test: the same build passed a headless-Chrome run against the real Backend/DB API code (13/13).

## Evidence (`10_Testing\Dashboard_Tests\`)
- `2026-11-19_Dashboard_Overview.png`
- `2026-11-19_Dashboard_CircuitOpen.png`
- screenshots of the detections search, alerts search, recovered dashboard and sign-out

## Planner coverage
- **Build basic React dashboard:** UI loads · Backend connection works · start simulation control · basic detection/alert display (4/4)
- **Connect dashboard to stored results:** dashboard retrieves DB-backed detection/alert data through Backend → DB Manager (1/1)

## Design notes for the report
- **Polling every 5 s:** simple, and the Backend stays stateless REST. Websockets are not needed at demo volume.
- **Token storage:** JWT in sessionStorage, cleared on sign-out or when the tab closes. A 401 returns the user to sign-in.
- **Failure handling in the UI:** a 503 from the Circuit Breaker shows a banner and keeps the last data, so the failure is visible but not destructive.
- **Removed from the mock design:** fields with no backing data (IPs, attack types, severities, nodes, alert status workflow), so the demo never shows invented data.

## Known limitations
- Dev server only (`npm.cmd run dev`); no production hosting.
- No paging. All rows are shown.
- recharts 2.x is marked deprecated upstream; the upgrade to 3.x is deferred until after the demo (API changes).
