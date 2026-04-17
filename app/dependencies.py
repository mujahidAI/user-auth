"""
FastAPI dependency providers.

Import ``get_current_user`` in any route that requires authentication.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth import decode_access_token
from app.db import get_user_by_id

# Parses the 'Authorization: Bearer <token>' header
_bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> dict:
    """
    Dependency that extracts and validates the JWT from the Authorization header.

    Raises HTTP 401 if the token is missing, malformed, expired, or refers to
    a user that no longer exists in the database.
    """
    _unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials  # raw JWT string
    user_id = decode_access_token(token)

    if user_id is None:
        raise _unauthorized

    user = get_user_by_id(user_id)
    if user is None:
        raise _unauthorized

    return user
