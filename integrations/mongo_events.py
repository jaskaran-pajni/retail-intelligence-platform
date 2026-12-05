"""Optional, best-effort NoSQL mirror for application events.

SQL is source of truth; cross-database atomicity is NOT claimed.
"""
import os


def mirror_event(payload: dict) -> bool:
    uri = os.getenv("MONGODB_URI")
    if not uri:
        return False
    try:
        from pymongo import MongoClient
        with MongoClient(uri, serverSelectionTimeoutMS=1000) as client:
            collection = client[os.getenv("MONGODB_DATABASE", "retail_platform")]["events"]
            collection.update_one({"_id": payload["event_id"]}, {"$setOnInsert": payload}, upsert=True)
        return True
    except Exception:
        return False
