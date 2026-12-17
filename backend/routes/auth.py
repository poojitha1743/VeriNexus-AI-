"""Authentication API routes."""

from fastapi import APIRouter, Depends

from backend.controllers import auth_controller
from backend.middleware.auth import get_current_user
from backend.models.schemas import AuthResponse, UserLogin, UserProfile, UserRegister

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(payload: UserRegister):
    return auth_controller.register_user(payload)


@router.post("/login", response_model=AuthResponse)
def login(payload: UserLogin):
    return auth_controller.login_user(payload)


@router.get("/me", response_model=UserProfile)
def me(user=Depends(get_current_user)):
    return UserProfile(
        id=user["id"],
        name=user["name"],
        email=user["email"],
        preferences=user.get("preferences", {}),
    )
