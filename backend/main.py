"""
PixelNest - Cloud-Native Photo Sharing Platform
FastAPI + MongoDB (Azure Cosmos DB) + Azure Blob Storage
COM769 Coursework 2
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os

from services.database import connect_db, close_db
from services.storage import storage_svc
from api.auth import router as auth_router
from api.photos import router as photo_router
from api.comments import router as comment_router
from api.ratings import router as rating_router
from api.search import router as search_router
from api.admin import router as admin_router
from config import cfg


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_db()
    os.makedirs("uploads/photos", exist_ok=True)
    os.makedirs("uploads/thumbnails", exist_ok=True)
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title="PixelNest API",
    description="Cloud-Native Photo Sharing Platform — COM769",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(auth_router,    prefix="/api/auth",     tags=["Auth"])
app.include_router(photo_router,   prefix="/api/photos",   tags=["Photos"])
app.include_router(comment_router, prefix="/api/comments", tags=["Comments"])
app.include_router(rating_router,  prefix="/api/ratings",  tags=["Ratings"])
app.include_router(search_router,  prefix="/api/search",   tags=["Search"])
app.include_router(admin_router,   prefix="/api/admin",    tags=["Admin"])


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": "PixelNest"}


# Serve uploaded files locally
uploads_path = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(uploads_path, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_path), name="uploads")

# Serve frontend HTML files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
