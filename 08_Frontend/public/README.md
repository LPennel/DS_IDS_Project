# Sentinel IDS — Distributed Network Intrusion Detection Frontend

React + Vite dashboard built from the project design proposal. Runs **fully without a backend** in demo mode.

## Start

Requires Node.js 18+.

```bash
npm install
npm run dev
```

Open http://localhost:5173. Sign in with **any nonempty username and password** (demo-only, not real authentication).

## Working demo features

- Responsive dashboard and navigation
- Demo sign-in/sign-out (session scoped, **not JWT security**)
- Start/stop simulated traffic replay, generating one event approximately every 1.4 seconds
- Binary Normal / Attack classification with synthetic confidence scores
- Automatic demo alerts on attack events
- Search and filter detections and alerts
- Update alert status: Open / Investigating / Resolved
- Live-updating summary cards, activity chart, recent detections, and alerts
- Demo data persists in browser localStorage across reloads

**Important:** Demo events are synthetic UNSW-NB15-*style* examples, not actual UNSW-NB15 records, ML predictions, live network capture, or security telemetry. Node and service health indicators are also simulated.

To reset demo records, clear this site's localStorage (`ids_demo_state_v2`).

## Backend integration (future)

Copy `.env.example` to `.env` and set `VITE_USE_MOCK_DATA=false` and `VITE_API_BASE_URL=http://localhost:8000`. The routes below are **proposed frontend contracts**, not confirmed implemented endpoints:

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/dashboard/summary` | Totals, alerts, node counts |
| GET | `/api/dashboard/activity` | Chart series |
| GET | `/api/detections` | Classified events |
| GET | `/api/alerts` | Alerts |
| PATCH | `/api/alerts/{id}` | Change alert status |
| GET | `/api/nodes` | Node health |
| POST | `/api/simulation/start` | Start replay |
| POST | `/api/simulation/stop` | Stop replay |

API mode needs a real JWT login flow before it is usable. The current login screen deliberately does not claim to authenticate against FastAPI. Replace demo login with `/api/auth/login` after the backend team confirms the contract, and coordinate field names, error responses, CORS, and polling or push updates.

## Build

```bash
npm run build
```
