# JWT Authentication: Test Result
**Test date:** 2026-11-17 · **Machine:** Saif's integration machine (Windows, OneDrive) · **Run by:** Saif
**Result:** ☑ PASS ☐ FAIL
**Requirement:** Graduate requirement "Security" → approved design, slides 9 and 10: JWT authentication + passwords stored as hashes.

## Components
| File | Owner | Change |
|---|---|---|
| `06_DB_Manager\src\db_manager_retrieve.py` | Lawson (review) | + `UsersRepository.get_by_username()`; fixes: `self.engine`, `get_id` restored |
| `06_DB_Manager\src\main.py` | Lawson (review) | + `GET /users/{username}` (internal, 404 if unknown) |
| `06_DB_Manager\src\create_user.py` | Lawson (review) | new: creates a user with a bcrypt hash, IDs `U-001`… |
| `05_Backend_API\src\auth.py` | Saif | new: bcrypt check, JWT HS256, 60 min expiry, `require_token` |
| `05_Backend_API\src\db_client.py` | Saif | + `get_user()` (via DB Manager REST + Circuit Breaker) |
| `05_Backend_API\src\main.py` | Saif | + `POST /auth/login`, `GET /auth/me`; token on `/simulate` + 3 read routes |
| `10_Testing\JWT_Tests\test_jwt_auth.py` | Saif | new: 14 checks |
| REST + Circuit Breaker tests | Saif | now log in first |

Packages: `PyJWT==2.15.1`, `bcrypt==5.0.0` (Backend); `bcrypt==5.0.0` (DB Manager).
Secret: `JWT_SECRET` env var only, random per session. Never stored in code or files.

## Results
| Step | Check | Result |
|---|---|---|
| 3 | Lawson's `main.py` unchanged before edit (SHA-256 `9D64FC5C…F01F0B`) | ✅ |
| 4 | `create_user.py`: Saif → `U-001`, stored `$2b$12$…` (60 chars) | ✅ |
| 4 | Plain-text `Test` user deleted; `/users/Test` → 404; `/users/Saif` → 200 | ✅ |
| 6 | **JWT test 14/14** (16:02:19): no token → 401 on `/alerts`, `/detections`, `/network_events`, `/auth/me`, `/simulate` · wrong password → 401 · unknown user → 401 (same message) · valid login → JWT (sub=Saif, user_id=U-001, 3600 s) · `/auth/me` and `/alerts` with token → 200 · tampered or garbage token → 401 | ✅ |
| 7 | REST read test with login **12/12** (16:08:44) | ✅ |
| 7 | Circuit Breaker test with login **10/10** (16:09:09): the "before timeout" check is skipped when the restart takes more than 15 s | ✅ |
| 8 | **Full flow with login:** pre-flight 2/2/1, CLOSED · login → token 3600 s · `/simulate` with token at 16:16:34 → 5 published · alerts read back with token: A-001/002/004/005 stamped 16:16:39–41 | ✅ |

## Updated performance numbers (after the 127.0.0.1 fix)
| | Healthy read | DB API down, real call | Circuit OPEN |
|---|---|---|---|
| Time | 0.03–0.08 s | ~2.0 s (was ~4 s) | 0.0 s |

## Planner coverage
- **Implement JWT authentication:** all 4 items (login endpoint · hashed passwords · JWT issuance · protected endpoint requires token)
- **Test authentication/security flow:** all 3 items (valid login gets JWT · protected route requires valid token · invalid login rejected)
- **Refactor DB Manager reads to Repository Pattern:** the users endpoint and `create_user` items are done; Lawson reviews the marked changes

## Where and why (for the report)
- **Where:** at the Backend, the only entry point the dashboard uses. The DB Manager API (127.0.0.1:8001) and Redis are not exposed to users.
- **Why JWT:** stateless. The signature and expiry are checked on each request with no session store or database call, which suits independent services.
- **Passwords:** bcrypt hashes only, salted and deliberately slow. The Backend fetches the hash through DB Manager REST, so the rule "Backend never queries MySQL" holds.
- **Login resilience:** login goes through the Circuit Breaker, so DB Manager down → 503, not a hang.
- **Usernames:** the error message is the same for an unknown user and a wrong password, and a dummy bcrypt check equalises the timing, so valid usernames cannot be discovered.

## Known limitations
- No refresh tokens or logout. A token is valid until it expires (60 min). Rotating `JWT_SECRET` revokes all tokens.
- No roles: every valid user can use every protected route (MVP scope).
- HTTP on localhost only; HTTPS is needed outside a demo.
- No login rate limiting.
- `SQLAlchemy_IDS_Test.py` re-creates a plain-text `Test` user. Do not run it against the demo database.
