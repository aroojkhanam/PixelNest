from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid, json

from services.database import get_db
from services.auth import current_creator, optional_user, current_user
from services.storage import storage_svc
from services.ai import ai_svc

router = APIRouter()

ALLOWED = {"image/jpeg", "image/png", "image/gif", "image/webp"}


def _fmt(p: dict, my_rating: int = None) -> dict:
    return {
        "id": p["_id"],
        "title": p.get("title", ""),
        "caption": p.get("caption", ""),
        "location": p.get("location", ""),
        "people_tagged": p.get("people_tagged", ""),
        "image_url": p.get("image_url", ""),
        "thumbnail_url": p.get("thumbnail_url", ""),
        "file_size": p.get("file_size", 0),
        "width": p.get("width", 0),
        "height": p.get("height", 0),
        "ai_tags": p.get("ai_tags", []),
        "ai_caption": p.get("ai_caption", ""),
        "view_count": p.get("view_count", 0),
        "avg_rating": round(p.get("avg_rating", 0.0), 2),
        "rating_count": p.get("rating_count", 0),
        "creator_id": p.get("creator_id", ""),
        "creator_name": p.get("creator_name", ""),
        "upload_date": str(p.get("upload_date", "")),
        "my_rating": my_rating,
    }


@router.post("/upload", status_code=201)
async def upload(
    title: str = Form(...),
    caption: str = Form(""),
    location: str = Form(""),
    people_tagged: str = Form(""),
    file: UploadFile = File(...),
    db=Depends(get_db),
    user=Depends(current_creator),
):
    ct = file.content_type or ""
    if ct not in ALLOWED:
        raise HTTPException(400, "Only JPG, PNG, GIF, WebP allowed")
    data = await file.read()
    if not data:
        raise HTTPException(400, "Empty file")
    from config import cfg
    if len(data) > cfg.MAX_FILE_MB * 1024 * 1024:
        raise HTTPException(400, f"Max file size is {cfg.MAX_FILE_MB}MB")

    img_url, thumb_url, blob_name, w, h = storage_svc.upload(data, file.filename or "photo.jpg", ct)

    tags, ai_cap = [], ""
    try:
        tags, ai_cap = ai_svc.tag_image(img_url)
    except Exception:
        pass

    pid = str(uuid.uuid4())
    photo = {
        "_id": pid,
        "title": title,
        "caption": caption,
        "location": location,
        "people_tagged": people_tagged,
        "image_url": img_url,
        "thumbnail_url": thumb_url,
        "blob_name": blob_name,
        "file_size": len(data),
        "width": w, "height": h,
        "ai_tags": tags,
        "ai_caption": ai_cap,
        "view_count": 0,
        "avg_rating": 0.0,
        "rating_count": 0,
        "creator_id": user["_id"],
        "creator_name": user.get("display_name", user["username"]),
        "upload_date": datetime.utcnow().isoformat(),
        "is_active": True,
    }
    await db.photos.insert_one(photo)
    return _fmt(photo)


@router.get("")
async def list_photos(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    sort: str = Query("newest"),
    db=Depends(get_db),
    user=Depends(optional_user),
):
    sort_map = {
        "newest": [("upload_date", -1)],
        "top_rated": [("avg_rating", -1), ("upload_date", -1)],
        "most_viewed": [("view_count", -1), ("upload_date", -1)],
    }
    s = sort_map.get(sort, sort_map["newest"])
    query = {"is_active": True}
    total = await db.photos.count_documents(query)
    photos = await db.photos.find(query, sort=s, skip=(page - 1) * size, limit=size).to_list(size)

    my_ratings = {}
    if user and photos:
        ids = [p["_id"] for p in photos]
        for pid in ids:
            r = await db.ratings.find_one({"photo_id": pid, "user_id": user["_id"]})
            if r:
                my_ratings[pid] = r["score"]

    return {
        "photos": [_fmt(p, my_ratings.get(p["_id"])) for p in photos],
        "total": total,
        "page": page,
        "total_pages": max(1, (total + size - 1) // size),
    }


@router.get("/mine")
async def my_photos(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    db=Depends(get_db),
    user=Depends(current_creator),
):
    query = {"creator_id": user["_id"], "is_active": True}
    total = await db.photos.count_documents(query)
    photos = await db.photos.find(query, sort=[("upload_date", -1)], skip=(page - 1) * size, limit=size).to_list(size)
    return {
        "photos": [_fmt(p) for p in photos],
        "total": total, "page": page,
        "total_pages": max(1, (total + size - 1) // size),
    }


@router.get("/{pid}")
async def get_photo(pid: str, db=Depends(get_db), user=Depends(optional_user)):
    p = await db.photos.find_one({"_id": pid, "is_active": True})
    if not p:
        raise HTTPException(404, "Photo not found")
    await db.photos.update_one({"_id": pid}, {"$inc": {"view_count": 1}})
    p["view_count"] = p.get("view_count", 0) + 1
    my_rating = None
    if user:
        r = await db.ratings.find_one({"photo_id": pid, "user_id": user["_id"]})
        if r:
            my_rating = r["score"]
    return _fmt(p, my_rating)


@router.delete("/{pid}", status_code=204)
async def delete_photo(pid: str, db=Depends(get_db), user=Depends(current_creator)):
    p = await db.photos.find_one({"_id": pid, "creator_id": user["_id"]})
    if not p:
        raise HTTPException(404, "Not found or not yours")
    await db.photos.update_one({"_id": pid}, {"$set": {"is_active": False}})


class UpdateIn(BaseModel):
    title: Optional[str] = None
    caption: Optional[str] = None
    location: Optional[str] = None
    people_tagged: Optional[str] = None


@router.put("/{pid}")
async def update_photo(pid: str, body: UpdateIn, db=Depends(get_db), user=Depends(current_creator)):
    p = await db.photos.find_one({"_id": pid, "creator_id": user["_id"], "is_active": True})
    if not p:
        raise HTTPException(404, "Not found or not yours")
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if updates:
        await db.photos.update_one({"_id": pid}, {"$set": updates})
    p.update(updates)
    return _fmt(p)
