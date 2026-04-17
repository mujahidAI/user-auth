"""
Application entry-point.

Run with:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI

from app.routes.auth_routes import router as auth_router
from app.routes.user_routes import router as user_router

app = FastAPI(
    title="User Auth API",
    description="JWT-based authentication with FastAPI — register, login, and protected routes.",
    version="1.0.0",
)

# Register route groups
app.include_router(auth_router)   # /register, /login
app.include_router(user_router)   # /users/me (protected)


@app.get("/", tags=["health"], summary="Health check")
def health_check() -> dict:
    """Simple liveness probe — returns 200 OK."""
    return {"status": "ok", "message": "User Auth API is running."}
