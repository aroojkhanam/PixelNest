from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime

from services.database import get_db
from services.auth import hash_pw, verify_pw, make_token, current_user

router = APIRouter()


class RegisterIn(BaseModel):
    username: str
    email: EmailStr
    password: str
    display_name: str = ""


class LoginIn(BaseModel):
    username: str
    password: str


def _safe(user: dict) -> dict:
    return {
        "id": user["_id"],
        "username": user["username"],
        "email": user["email"],
        "display_name": user.get("display_name", user["username"]),
        "role": user["role"],
        "created_at": str(user.get("created_at", "")),
    }


@router.post("/register", status_code=201)
async def register(body: RegisterIn, db=Depends(get_db)):
    if len(body.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")
    if await db.users.find_one({"username": body.username}):
        raise HTTPException(400, "Username already taken")
    if await db.users.find_one({"email": body.email}):
        raise HTTPException(400, "Email already registered")

    import uuid
    uid = str(uuid.uuid4())
    user = {
        "_id": uid,
        "username": body.username.lower(),
        "email": body.email,
        "password_hash": hash_pw(body.password),
        "display_name": body.display_name or body.username,
        "role": "consumer",
        "is_active": True,
        "created_at": datetime.utcnow().isoformat(),
    }
    await db.users.insert_one(user)
    token = make_token(uid, "consumer")
    return {"token": token, "user": _safe(user)}


@router.post("/login")
async def login(body: LoginIn, db=Depends(get_db)):
    user = await db.users.find_one({"username": body.username.lower()})
    if not user:
        user = await db.users.find_one({"email": body.username})
    if not user or not verify_pw(body.password, user["password_hash"]):
        raise HTTPException(401, "Invalid username or password")
    if not user.get("is_active", True):
        raise HTTPException(400, "Account is deactivated")
    token = make_token(user["_id"], user["role"])
    return {"token": token, "user": _safe(user)}


@router.get("/me")
async def me(user=Depends(current_user)):
    return _safe(user)
