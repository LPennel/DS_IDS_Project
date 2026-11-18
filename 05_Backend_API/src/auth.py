## Owner: Saif Kidwai (Backend)
## JWT authentication (approved design, slide 10):
##   POST /auth/login -> Backend checks the bcrypt hash (fetched from the
##   DB Manager via REST, never from MySQL directly) -> issues a signed JWT.
##   Protected routes require "Authorization: Bearer <token>".
##
## The signing secret comes ONLY from the JWT_SECRET environment variable.
## Never put a real secret in code or in the repository.

import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET environment variable is not set."
    )

JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = 60

# Used when the username does not exist, so a wrong username takes as long
# as a wrong password (attackers cannot discover valid usernames by timing).
_DUMMY_HASH = bcrypt.hashpw(b"not-a-real-password", bcrypt.gensalt())

_bearer = HTTPBearer(auto_error=False)


def password_matches(password, password_hash):
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8")
        )
    except ValueError:
        # Stored value is not a valid bcrypt hash (e.g. plain text) -> reject
        return False


def check_login(user, password):
    """user = dict from DB Manager, or None if the username does not exist."""
    if user is None:
        bcrypt.checkpw(password.encode("utf-8"), _DUMMY_HASH)
        return False
    return password_matches(password, user["password_hash"])


def create_access_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user["user_name"],
        "user_id": user["user_id"],
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def require_token(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer)
):
    """FastAPI dependency: add to any route that must be protected."""
    unauthorized = HTTPException(
        status_code=401,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token expired, please log in again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise unauthorized

    return payload
