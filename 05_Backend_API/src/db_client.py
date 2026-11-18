## Owner: Saif Kidwai (Backend)
## Single call point for Backend -> DB Manager REST API.
## Every read from the DB Manager goes through get_from_db_manager(),
## and every call passes through the Circuit Breaker.

from urllib.parse import quote

import requests
from fastapi import HTTPException

from .circuit_breaker import CircuitBreaker, CircuitOpenError


# 127.0.0.1, not "localhost": on Windows "localhost" tries IPv6 first
# and adds ~2 s to every call (measured 2.02 s -> 0.02 s).
DB_MANAGER_URL = "http://127.0.0.1:8001"

TIMEOUT_SECONDS = 5

# 3 failures in a row -> OPEN; after 15 s allow one trial call
db_breaker = CircuitBreaker(
    name="db-manager",
    failure_threshold=3,
    recovery_timeout=15
)


def get_from_db_manager(path):

    # 1. Fast-fail if the circuit is OPEN (no network call at all)
    try:
        db_breaker.before_call()
    except CircuitOpenError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"DB Manager unavailable ({exc})"
        )

    # 2. Real call
    try:
        response = requests.get(
            f"{DB_MANAGER_URL}{path}",
            timeout=TIMEOUT_SECONDS
        )
    except requests.RequestException as exc:
        # Connection refused, timeout, DNS ... -> counts as a failure
        db_breaker.record_failure()
        raise HTTPException(
            status_code=503,
            detail=f"DB Manager unavailable ({type(exc).__name__})"
        )

    if response.status_code >= 500:
        # DB Manager is up but broken (e.g. MySQL down) -> failure
        db_breaker.record_failure()
        raise HTTPException(
            status_code=503,
            detail=f"DB Manager error (HTTP {response.status_code})"
        )

    # 2xx/4xx means the DB Manager answered -> the service is healthy
    db_breaker.record_success()

    response.raise_for_status()

    return response.json()


def breaker_status():
    return db_breaker.status()


def get_user(username):
    """Returns the user dict from the DB Manager, or None if it does not exist.
    Goes through get_from_db_manager(), so login is also protected by the
    Circuit Breaker (DB Manager down -> 503, not a hang)."""
    try:
        return get_from_db_manager(f"/users/{quote(username, safe='')}")["user"]
    except requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:
            return None
        raise
