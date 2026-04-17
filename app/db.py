"""
In-memory user store.

Using a plain dict keyed by email for simplicity; swap in a real DB later
without touching any auth or route logic — just replace these helpers.
"""

from typing import Optional

# Structure: { email: { "id": str, "email": str, "hashed_password": str } }
_users: dict[str, dict] = {}


def get_user_by_email(email: str) -> Optional[dict]:
    """Return the stored user record for *email*, or None if not found."""
    return _users.get(email)


def get_user_by_id(user_id: str) -> Optional[dict]:
    """Return the stored user record for *user_id*, or None if not found."""
    for user in _users.values():
        if user["id"] == user_id:
            return user
    return None


def create_user(user_id: str, email: str, hashed_password: str) -> dict:
    """Insert a new user record and return it."""
    record = {
        "id": user_id,
        "email": email,
        "hashed_password": hashed_password,
    }
    _users[email] = record
    return record
