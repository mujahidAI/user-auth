"""
Authentication routes: /register and /login.
"""

import uuid

from fastapi import APIRouter, HTTPException, status

from app.auth import create_access_token, hash_password, verify_password
from app.db import create_user, get_user_by_email
from app.schemas import TokenResponse, UserRegisterRequest, UserLoginRequest, UserResponse

router = APIRouter(tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(payload: UserRegisterRequest) -> UserResponse:
    """
    Create a new account.

    - Validates email format via Pydantic (EmailStr).
    - Hashes the password with bcrypt before storing.
    - Returns the created user without the password.
    - Rejects duplicate emails with 409 Conflict.
    """
    if get_user_by_email(payload.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    user_id = str(uuid.uuid4())
    hashed = hash_password(payload.password)
    user = create_user(user_id=user_id, email=payload.email, hashed_password=hashed)

    return UserResponse(id=user["id"], email=user["email"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in and receive a JWT",
)
def login(payload: UserLoginRequest) -> TokenResponse:
    """
    Authenticate a user and return a signed JWT.

    Uses a generic error message for both "user not found" and "wrong
    password" to avoid leaking which emails are registered.
    """
    _invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
    )

    user = get_user_by_email(payload.email)
    if user is None:
        raise _invalid

    if not verify_password(payload.password, user["hashed_password"]):
        raise _invalid

    token = create_access_token(user_id=user["id"])
    return TokenResponse(access_token=token)
