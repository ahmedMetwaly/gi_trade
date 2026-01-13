from datetime import datetime
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from ..db import get_db
from ..schemas import TokenPair, UserCreate, UserOut
from ..services.auth import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(payload: UserCreate):
    db = get_db()
    if db.users.find_one({"email": payload.email}):
        raise HTTPException(status_code=400, detail="Email already exists")
    user = {
        "email": payload.email,
        "passwordHash": hash_password(payload.password),
        "createdAt": datetime.utcnow(),
    }
    result = db.users.insert_one(user)
    user["_id"] = str(result.inserted_id)
    return user

@router.post("/login", response_model=TokenPair)
def login(payload: UserCreate):
    db = get_db()
    user = db.users.find_one({"email": payload.email})
    if not user or not verify_password(payload.password, user["passwordHash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user_id = str(user["_id"])
    return TokenPair(
        accessToken=create_access_token(user_id),
        refreshToken=create_refresh_token(user_id),
    )

@router.post("/refresh", response_model=TokenPair)
def refresh():
    raise HTTPException(status_code=501, detail="Refresh token flow is not implemented")
