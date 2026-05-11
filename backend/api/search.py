from fastapi import APIRouter, Depends, Query
from services.database import get_db

router = APIRouter()


@router.get("")
async def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=48),
    db=Depends(get_db),
):
    term = q.lower()
    # Text search across multiple fields
    all_photos = await db.photos.find({"is_active": True}, sort=[("avg_rating", -1)], limit=500).to_list(500)
    
    matched = []
    for p in all_photos:
        searchable = " ".join([
            p.get("title", ""),
            p.get("caption", ""),
            p.get("location", ""),
            p.get("people_tagged", ""),
            " ".join(p.get("ai_tags", [])),
            p.get("ai_caption", ""),
        ]).lower()
        if term in searchable:
            matched.append(p)

    total = len(matched)
    paginated = matched[(page - 1) * size: page * size]

    def _fmt(p):
        return {
            "id": p["_id"], "title": p.get("title", ""),
            "caption": p.get("caption", ""), "location": p.get("location", ""),
            "thumbnail_url": p.get("thumbnail_url", ""), "image_url": p.get("image_url", ""),
            "avg_rating": round(p.get("avg_rating", 0), 2),
            "view_count": p.get("view_count", 0),
            "creator_name": p.get("creator_name", ""),
            "upload_date": str(p.get("upload_date", "")),
            "ai_tags": p.get("ai_tags", []),
        }

    return {
        "photos": [_fmt(p) for p in paginated],
        "total": total, "page": page,
        "total_pages": max(1, (total + size - 1) // size),
    }
