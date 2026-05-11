"""
Auth utilities using argon2-cffi for password hashing (different from PhotoShare's bcrypt).
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
from jose import JWTError, jwt
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from config import cfg
from services.database import get_db

_ph = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=2)
_bearer = HTTPBearer()
_bearer_opt = HTTPBearer(auto_error=False)


def hash_pw(password: str) -> str:
    return _ph.hash(password)


def verify_pw(password: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def make_token(user_id: str, role: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=cfg.JWT_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": str(user_id), "role": role, "exp": exp},
        cfg.JWT_SECRET,
        algorithm=cfg.JWT_ALGORITHM,
    )


def _decode(token: str) -> dict:
    try:
        return jwt.decode(token, cfg.JWT_SECRET, algorithms=[cfg.JWT_ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


async def current_user(
    creds: HTTPAuthorizationCredentials = Depends(_bearer),
    db=Depends(get_db),
):
    payload = _decode(creds.credentials)
    uid = payload.get("sub")
    user = await db.users.find_one({"_id": uid})
    if not user or not user.get("is_active", True):
        raise HTTPException(status_code=401, detail="User not found")
    return user


async def current_creator(user=Depends(current_user)):
    if user.get("role") not in ("creator", "admin"):
        raise HTTPException(status_code=403, detail="Creator account required")
    return user


async def current_admin(user=Depends(current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


async def optional_user(
    creds: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_opt),
    db=Depends(get_db),
):
    if not creds:
        return None
    try:
        payload = _decode(creds.credentials)
        uid = payload.get("sub")
        return await db.users.find_one({"_id": uid})
    except Exception:
        return None
