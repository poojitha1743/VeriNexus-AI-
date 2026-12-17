"""MongoDB database connection, collection helpers, and index initialization."""

from typing import Optional
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

from backend.config import get_settings

_client: Optional[MongoClient] = None
_db_override: Optional[Database] = None


def get_mongo_client() -> MongoClient:
    """Return singleton MongoClient with short selection timeout."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=4000)
    return _client


def get_database() -> Database:
    """Return active MongoDB Database instance."""
    if _db_override is not None:
        return _db_override
    settings = get_settings()
    return get_mongo_client()[settings.MONGO_DB_NAME]


def set_database_for_testing(db: Optional[Database]) -> None:
    """Override database instance during pytest runs."""
    global _db_override
    _db_override = db


def init_indexes(db: Optional[Database] = None) -> None:
    """Ensure required MongoDB indexes exist."""
    target_db = db if db is not None else get_database()
    target_db["users"].create_index([("email", ASCENDING)], unique=True)
    target_db["travel_plans"].create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    target_db["travel_history"].create_index([("user_id", ASCENDING), ("searched_at", DESCENDING)])
    target_db["destinations"].create_index([("destination_key", ASCENDING)], unique=True)


def check_mongo_health() -> dict:
    """Ping MongoDB and return connection status."""
    try:
        client = get_mongo_client()
        client.admin.command("ping")
        db = get_database()
        return {"connected": True, "database": db.name}
    except Exception as exc:
        return {"connected": False, "error": str(exc)}
