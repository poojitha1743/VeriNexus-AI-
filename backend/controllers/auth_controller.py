"""Authentication controller backed by MongoDB users collection."""

from datetime import datetime, timezone
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from backend.database import get_database
from backend.middleware.auth import create_access_token, hash_password, verify_password
from backend.models.schemas import AuthResponse, UserLogin, UserProfile, UserRegister


def register_user(payload: UserRegister) -> AuthResponse:
    db = get_database()
    email = payload.email.lower().strip()
    now = datetime.now(timezone.utc)
    doc = {
        "name": payload.name.strip(),
        "email": email,
        "password_hash": hash_password(payload.password),
        "preferences": {},
        "created_at": now,
        "updated_at": now,
    }
    try:
        res = db["users"].insert_one(doc)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc

    uid = str(res.inserted_id)
    token = create_access_token(uid, email, doc["name"])
    return AuthResponse(
        access_token=token,
        user=UserProfile(id=uid, name=doc["name"], email=email, preferences={}),
    )


def login_user(payload: UserLogin) -> AuthResponse:
    db = get_database()
    email = payload.email.lower().strip()
    user = db["users"].find_one({"email": email})
    if not user or not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    uid = str(user["_id"])
    token = create_access_token(uid, user["email"], user["name"])
    return AuthResponse(
        access_token=token,
        user=UserProfile(
            id=uid,
            name=user["name"],
            email=user["email"],
            preferences=user.get("preferences", {}),
        ),
    )
