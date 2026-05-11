from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
import uuid

from services.database import get_db
from services.auth import current_admin, hash_pw

router = APIRouter()


class CreatorIn(BaseModel):
    username: str
    email: EmailStr
    password: str
    display_name: str = ""


@router.post("/seed", status_code=201)
async def seed_admin(db=Depends(get_db)):
    """One-time: create the default admin account."""
    existing = await db.users.find_one({"username": "admin"})
    if existing:
        return {"message": "Admin already exists"}
    uid = str(uuid.uuid4())
    await db.users.insert_one({
        "_id": uid,
        "username": "admin",
        "email": "admin@pixelnest.app",
        "password_hash": hash_pw("Admin@1234"),
        "display_name": "Platform Admin",
        "role": "admin",
        "is_active": True,
        "created_at": datetime.utcnow().isoformat(),
    })
    return {"message": "Admin created", "username": "admin", "password": "Admin@1234"}


@router.post("/creators", status_code=201)
async def create_creator(body: CreatorIn, db=Depends(get_db), _=Depends(current_admin)):
    if len(body.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")
    if await db.users.find_one({"username": body.username}):
        raise HTTPException(400, "Username already taken")
    if await db.users.find_one({"email": body.email}):
        raise HTTPException(400, "Email already registered")
    uid = str(uuid.uuid4())
    user = {
        "_id": uid,
        "username": body.username.lower(),
        "email": body.email,
        "password_hash": hash_pw(body.password),
        "display_name": body.display_name or body.username,
        "role": "creator",
        "is_active": True,
        "created_at": datetime.utcnow().isoformat(),
    }
    await db.users.insert_one(user)
    return {"id": uid, "username": user["username"], "role": "creator"}


@router.get("/users")
async def list_users(db=Depends(get_db), _=Depends(current_admin)):
    users = await db.users.find({}, limit=200).to_list(200)
    return [{"id": u["_id"], "username": u["username"], "email": u["email"],
             "role": u["role"], "created_at": str(u.get("created_at", ""))} for u in users]


@router.get("/stats")
async def stats(db=Depends(get_db), _=Depends(current_admin)):
    return {
        "total_photos": await db.photos.count_documents({"is_active": True}),
        "total_users": await db.users.count_documents({}),
        "total_comments": await db.comments.count_documents({}),
        "total_ratings": await db.ratings.count_documents({}),
    }
