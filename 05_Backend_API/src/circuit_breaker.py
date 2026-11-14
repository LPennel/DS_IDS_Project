## Owner: Saif Kidwai (Backend)
## Circuit Breaker for Backend -> DB Manager REST calls (approved design, slide 10).
##
## States:
##   CLOSED     normal. Calls go through. Consecutive failures are counted.
##   OPEN       after FAILURE_THRESHOLD failures in a row. Calls are rejected
##              immediately (no network wait) until RECOVERY_TIMEOUT passes.
##   HALF_OPEN  after the timeout. ONE trial call is allowed through.
##              Success -> CLOSED. Failure -> OPEN again (timer restarts).
##
## Thread-safe: FastAPI runs sync routes in a thread pool, so several
## dashboard requests can hit the breaker at the same time.

import threading
import time
from datetime import datetime


CLOSED = "CLOSED"
OPEN = "OPEN"
HALF_OPEN = "HALF_OPEN"


class CircuitOpenError(Exception):
    """Raised when a call is rejected because the circuit is OPEN."""


class CircuitBreaker:

    def __init__(self, name, failure_threshold=3, recovery_timeout=15):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self._lock = threading.Lock()
        self._state = CLOSED
        self._failure_count = 0
        self._opened_at = None          # time.monotonic() when it opened
        self._trial_in_progress = False
        self._last_change = datetime.now().isoformat(timespec="seconds")

    # ---------- state changes (call only while holding the lock) ----------

    def _set_state(self, new_state):
        if new_state != self._state:
            print(
                f"CIRCUIT BREAKER [{self.name}]: "
                f"{self._state} -> {new_state}"
            )
            self._state = new_state
            self._last_change = datetime.now().isoformat(timespec="seconds")

    # ---------- public API ----------

    def before_call(self):
        """Decide whether a call may go through. Raises CircuitOpenError if not."""
        with self._lock:
            if self._state == OPEN:
                waited = time.monotonic() - self._opened_at
                if waited >= self.recovery_timeout:
                    self._set_state(HALF_OPEN)
                else:
                    retry_in = round(self.recovery_timeout - waited, 1)
                    raise CircuitOpenError(
                        f"circuit OPEN, retry in {retry_in} s"
                    )

            if self._state == HALF_OPEN:
                if self._trial_in_progress:
                    raise CircuitOpenError(
                        "circuit HALF_OPEN, trial call in progress"
                    )
                self._trial_in_progress = True

    def record_success(self):
        with self._lock:
            self._trial_in_progress = False
            self._failure_count = 0
            self._set_state(CLOSED)

    def record_failure(self):
        with self._lock:
            self._trial_in_progress = False
            self._failure_count += 1

            if (self._state == HALF_OPEN
                    or self._failure_count >= self.failure_threshold):
                self._opened_at = time.monotonic()
                self._set_state(OPEN)

    def status(self):
        with self._lock:
            retry_in = None
            if self._state == OPEN:
                retry_in = max(
                    0.0,
                    round(self.recovery_timeout
                          - (time.monotonic() - self._opened_at), 1)
                )
            return {
                "name": self.name,
                "state": self._state,
                "failure_count": self._failure_count,
                "failure_threshold": self.failure_threshold,
                "recovery_timeout_seconds": self.recovery_timeout,
                "retry_in_seconds": retry_in,
                "last_state_change": self._last_change,
            }
