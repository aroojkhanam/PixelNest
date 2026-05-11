"""
MongoDB connection using Motor (async driver).
Falls back to a simple JSON file store if MongoDB is not available.
In production: Azure Cosmos DB for MongoDB API.
"""

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING, TEXT
from config import cfg
import asyncio

_client: AsyncIOMotorClient = None
_db = None


async def connect_db():
    global _client, _db
    try:
        _client = AsyncIOMotorClient(cfg.MONGO_URI, serverSelectionTimeoutMS=3000)
        await _client.server_info()
        _db = _client[cfg.MONGO_DB]
        await _create_indexes()
        print("✅ MongoDB connected")
    except Exception as e:
        print(f"⚠️  MongoDB not available ({e}). Using JSON fallback.")
        _db = JsonFallbackDB()
    await _seed_admin()


async def _seed_admin():
    from services.auth import hash_pw
    import uuid
    from datetime import datetime
    existing = await _db.users.find_one({"username": "admin"})
    if not existing:
        await _db.users.insert_one({
            "_id": str(uuid.uuid4()),
            "username": "admin",
            "email": "admin@pixelnest.app",
            "password_hash": hash_pw("Admin@1234"),
            "display_name": "Platform Admin",
            "role": "admin",
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
        })
        print("✅ Default admin created (username: admin / password: Admin@1234)")


async def close_db():
    global _client
    if _client:
        _client.close()


async def _create_indexes():
    await _db.users.create_index([("username", ASCENDING)], unique=True)
    await _db.users.create_index([("email", ASCENDING)], unique=True)
    await _db.photos.create_index([("creator_id", ASCENDING)])
    await _db.photos.create_index([("upload_date", DESCENDING)])
    await _db.photos.create_index([
        ("title", TEXT), ("caption", TEXT),
        ("location", TEXT), ("people_tagged", TEXT)
    ])
    await _db.comments.create_index([("photo_id", ASCENDING)])
    await _db.ratings.create_index([("photo_id", ASCENDING), ("user_id", ASCENDING)], unique=True)


def get_db():
    return _db


# ── JSON Fallback DB (when MongoDB not installed) ─────────────────────────────

import json, os
from datetime import datetime


class _JsonCursor:
    """Cursor-like wrapper that supports both `await cursor` and `await cursor.to_list(n)`."""
    def __init__(self, data):
        self._data = data

    def __await__(self):
        return self._resolve().__await__()

    async def _resolve(self):
        return self._data

    async def to_list(self, length=None):
        return self._data if length is None else self._data[:length]


class JsonCollection:
    def __init__(self, path):
        self.path = path
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path) as f:
                self._data = json.load(f)
        else:
            self._data = []

    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self._data, f, default=str, indent=2)

    async def insert_one(self, doc):
        import uuid
        doc["_id"] = str(uuid.uuid4())
        self._data.append(doc)
        self._save()
        class R:
            inserted_id = doc["_id"]
        return R()

    async def find_one(self, query):
        for doc in self._data:
            if all(doc.get(k) == v for k, v in query.items() if not isinstance(v, dict)):
                return doc
        return None

    def find(self, query=None, sort=None, skip=0, limit=100):
        results = list(self._data)
        if query:
            results = [d for d in results if all(
                d.get(k) == v for k, v in query.items()
                if not isinstance(v, dict) and k != "$text"
            )]
        if sort:
            for key, direction in reversed(sort):
                results.sort(key=lambda x: x.get(key, ""), reverse=(direction == -1))
        return _JsonCursor(results[skip: skip + limit])

    async def count_documents(self, query=None):
        if not query:
            return len(self._data)
        return len([d for d in self._data if all(
            d.get(k) == v for k, v in (query or {}).items()
            if not isinstance(v, dict)
        )])

    async def update_one(self, query, update, upsert=False):
        for i, doc in enumerate(self._data):
            if all(doc.get(k) == v for k, v in query.items() if not isinstance(v, dict)):
                if "$set" in update:
                    self._data[i].update(update["$set"])
                if "$inc" in update:
                    for k, v in update["$inc"].items():
                        self._data[i][k] = self._data[i].get(k, 0) + v
                self._save()
                return
        if upsert:
            new_doc = {**{k: v for k, v in query.items()}}
            if "$set" in update:
                new_doc.update(update["$set"])
            await self.insert_one(new_doc)

    async def delete_one(self, query):
        for i, doc in enumerate(self._data):
            if all(doc.get(k) == v for k, v in query.items() if not isinstance(v, dict)):
                self._data.pop(i)
                self._save()
                return

    async def create_index(self, *args, **kwargs):
        pass  # No-op for fallback


class JsonFallbackDB:
    def __init__(self):
        os.makedirs("jsondb", exist_ok=True)
        self.users = JsonCollection("jsondb/users.json")
        self.photos = JsonCollection("jsondb/photos.json")
        self.comments = JsonCollection("jsondb/comments.json")
        self.ratings = JsonCollection("jsondb/ratings.json")
