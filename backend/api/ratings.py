from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime
import uuid

from services.database import get_db
from services.auth import current_user

router = APIRouter()


class RateIn(BaseModel):
    score: int


@router.post("/{pid}")
async def rate(pid: str, body: RateIn, db=Depends(get_db), user=Depends(current_user)):
    if not 1 <= body.score <= 5:
        raise HTTPException(400, "Score must be 1-5")
    p = await db.photos.find_one({"_id": pid, "is_active": True})
    if not p:
        raise HTTPException(404, "Photo not found")

    existing = await db.ratings.find_one({"photo_id": pid, "user_id": user["_id"]})
    if existing:
        await db.ratings.update_one(
            {"photo_id": pid, "user_id": user["_id"]},
            {"$set": {"score": body.score}},
        )
    else:
        await db.ratings.insert_one({
            "_id": str(uuid.uuid4()),
            "photo_id": pid,
            "user_id": user["_id"],
            "score": body.score,
            "created_at": datetime.utcnow().isoformat(),
        })

    # Recalculate average
    all_ratings = await db.ratings.find({"photo_id": pid}, limit=10000)
    scores = [r["score"] for r in all_ratings]
    avg = round(sum(scores) / len(scores), 2) if scores else 0.0
    await db.photos.update_one(
        {"_id": pid},
        {"$set": {"avg_rating": avg, "rating_count": len(scores)}},
    )
    return {"avg_rating": avg, "rating_count": len(scores), "your_score": body.score}
