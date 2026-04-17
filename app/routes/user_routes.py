"""
User-facing routes (protected).
"""

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.schemas import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the currently authenticated user",
)
def get_me(current_user: dict = Depends(get_current_user)) -> UserResponse:
    """
    Protected endpoint — requires a valid Bearer JWT.

    Returns the email and ID of the token owner.
    Password is never included in the response.
    """
    return UserResponse(id=current_user["id"], email=current_user["email"])
