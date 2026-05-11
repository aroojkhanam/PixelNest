from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime
import uuid

from services.database import get_db
from services.auth import current_user, current_admin
from services.ai import ai_svc

router = APIRouter()


class CommentIn(BaseModel):
    content: str


@router.post("/{pid}", status_code=201)
async def add_comment(pid: str, body: CommentIn, db=Depends(get_db), user=Depends(current_user)):
    if not body.content.strip():
        raise HTTPException(400, "Comment cannot be empty")
    p = await db.photos.find_one({"_id": pid, "is_active": True})
    if not p:
        raise HTTPException(404, "Photo not found")

    sentiment, score = ai_svc.sentiment(body.content)

    cid = str(uuid.uuid4())
    comment = {
        "_id": cid,
        "photo_id": pid,
        "author_id": user["_id"],
        "author_name": user.get("display_name", user["username"]),
        "content": body.content,
        "sentiment": sentiment,
        "sentiment_score": score,
        "created_at": datetime.utcnow().isoformat(),
    }
    await db.comments.insert_one(comment)
    return comment


@router.get("/{pid}")
async def get_comments(pid: str, db=Depends(get_db)):
    comments = await db.comments.find({"photo_id": pid}, sort=[("created_at", -1)], limit=50).to_list(50)
    return comments


@router.delete("/{cid}/delete", status_code=204)
async def delete_comment(cid: str, db=Depends(get_db), user=Depends(current_user)):
    c = await db.comments.find_one({"_id": cid})
    if not c:
        raise HTTPException(404, "Not found")
    if c["author_id"] != user["_id"] and user.get("role") != "admin":
        raise HTTPException(403, "Not yours")
    await db.comments.delete_one({"_id": cid})
