# Dashboard Test Checklist v0.2 (Sentinel IDS, merged version)
**Owner:** Lawson (lead) · Anthony (runs the checklist and takes screenshots) · **Planner:** Build basic React dashboard · Connect dashboard to stored results

**Before you start**
- All 6 services are running per `CORE_INTEGRATION_RUNBOOK.md`, with a pre-flight result of 2 / 2 / 1 and CLOSED.
- The dashboard is started with `npm.cmd run dev`.
- Open **http://localhost:5173**.

Save screenshots to `10_Testing\Dashboard_Tests\` as `2026-11-xx_Dashboard_<step>.png`.

| # | Do | Expected | ✔ |
|---|---|---|---|
| 1 | Open http://localhost:5173 | "SENTINEL IDS" sign-in page | ☐ |
| 2 | Sign in with a **wrong** password | Red "Invalid username or password" | ☐ |
| 3 | Sign in correctly | Overview loads; your username shown bottom-left; top bar **DB LINK: CLOSED** (green dot) | ☐ |
| 4 | Check the cards | Counts match MySQL (e.g. 5 events / 4 attacks / 1 normal / 4 alerts) | ☐ |
| 5 | Note the time, click **Run simulation** | Blue notice "Published 5 UNSW-NB15 demo events …" | ☐ |
| 6 | Wait about 10 s | Chart shows a bar pair for this minute; Recent detections and Latest alerts show the new time. Screenshot: `_Overview.png` | ☐ |
| 7 | **Detections** page: filter **Attack**, then search `EVT-003` | Attack filter hides EVT-003; searching with the filter set to All shows EVT-003 as NORMAL | ☐ |
| 8 | **Security alerts** page: search `A-002` | One row: A-002 / EVT-002 / ATTACK / 100.0% | ☐ |
| 9 | Stop the DB Manager API (Tab F, Ctrl+C), wait about 20 s, open **System status** | Red banner "Data unavailable … circuit OPEN"; **DB LINK: OPEN**; breaker shows failures 3/3. Screenshot: `_CircuitOpen.png` | ☐ |
| 10 | Restart Tab F and wait about 20 s | Banner disappears; **DB LINK: CLOSED** | ☐ |
| 11 | **Sign out**; then restart the Backend (Tab E) and reload | Sign-out returns to the sign-in page. After the Backend restart, an old session shows "Your session has expired" | ☐ |

**Result:** ☐ PASS ☐ FAIL · Tested by: ______ · Date: ______

**Requirement mapping:** front-end UI (course requirement) · REST UI → Backend · JWT-protected access and hashed passwords (slide 10) · Circuit Breaker visible to the user (slide 10) · dashboard data retrieved through Backend → DB Manager (Planner "Connect dashboard to stored results").
