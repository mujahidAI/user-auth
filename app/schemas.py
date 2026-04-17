"""
Pydantic schemas for request validation and response serialization.
"""

from pydantic import BaseModel, EmailStr


# ── Request schemas ──────────────────────────────────────────────────────────

class UserRegisterRequest(BaseModel):
    """Fields required when a client registers a new account."""
    email: EmailStr
    password: str


class UserLoginRequest(BaseModel):
    """Fields required when a client attempts to log in."""
    email: EmailStr
    password: str


# ── Response schemas ─────────────────────────────────────────────────────────

class UserResponse(BaseModel):
    """Public user representation — password is intentionally excluded."""
    id: str
    email: EmailStr


class TokenResponse(BaseModel):
    """JWT access-token envelope returned after a successful login."""
    access_token: str
    token_type: str = "bearer"
