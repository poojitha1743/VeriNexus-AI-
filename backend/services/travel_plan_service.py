"""MongoDB persistence service for travel plans, destinations, and user travel history."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from bson import ObjectId

from backend.database import get_database


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def save_travel_plan(
    user_id: Optional[str],
    plan_dict: Dict[str, Any],
    custom_title: Optional[str] = None,
) -> Dict[str, Any]:
    """Persist a generated travel plan and destination metadata into MongoDB."""
    db = get_database()
    now = _utcnow()

    doc = dict(plan_dict)
    if custom_title:
        doc["trip_title"] = custom_title.strip()
    doc["user_id"] = user_id or "guest"
    doc["saved_at"] = now
    doc["created_at"] = doc.get("created_at") or now

    # Ensure date/datetime objects inside preferences are ISO strings for clean BSON storage
    prefs = doc.get("preferences") or {}
    for k in ("departure_date", "return_date"):
        if k in prefs and not isinstance(prefs[k], str):
            prefs[k] = str(prefs[k])
    doc["preferences"] = prefs

    res = db["travel_plans"].insert_one(doc)
    plan_id = str(res.inserted_id)
    doc["plan_id"] = plan_id

    # Cache destination info in `destinations` collection
    dest_summary = doc.get("destination_summary") or {}
    dest_name = dest_summary.get("name") or prefs.get("destination", "")
    if dest_name:
        db["destinations"].update_one(
            {"destination_key": dest_name.lower()},
            {
                "$set": {
                    "destination_key": dest_name.lower(),
                    "name": dest_name,
                    "country": dest_summary.get("country"),
                    "overview": dest_summary.get("overview"),
                    "attractions_count": len(doc.get("attractions") or []),
                    "updated_at": now,
                }
            },
            upsert=True,
        )

    # Record entry in travel_history
    db["travel_history"].insert_one(
        {
            "user_id": user_id or "guest",
            "plan_id": plan_id,
            "destination": prefs.get("destination"),
            "departure_date": prefs.get("departure_date"),
            "return_date": prefs.get("return_date"),
            "total_budget": prefs.get("total_budget"),
            "currency": prefs.get("currency", "USD"),
            "searched_at": now,
        }
    )

    doc.pop("_id", None)
    return doc


def record_search_history(user_id: Optional[str], preferences: Dict[str, Any], trip_title: str) -> None:
    """Log a generated plan request in MongoDB travel_history even before manual saving."""
    db = get_database()
    db["travel_history"].insert_one(
        {
            "user_id": user_id or "guest",
            "plan_id": None,
            "trip_title": trip_title,
            "destination": preferences.get("destination"),
            "departure_date": str(preferences.get("departure_date")),
            "return_date": str(preferences.get("return_date")),
            "total_budget": preferences.get("total_budget"),
            "currency": preferences.get("currency", "USD"),
            "searched_at": _utcnow(),
        }
    )


def list_saved_plans(user_id: str, limit: int = 30) -> List[Dict[str, Any]]:
    """List saved travel plans belonging to a user."""
    db = get_database()
    cursor = db["travel_plans"].find({"user_id": user_id}).sort("saved_at", -1).limit(limit)
    results: List[Dict[str, Any]] = []
    for doc in cursor:
        doc["plan_id"] = str(doc.pop("_id"))
        results.append(doc)
    return results


def get_saved_plan(plan_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve a single saved travel plan by ID (enforcing ownership if user_id provided)."""
    db = get_database()
    try:
        oid = ObjectId(plan_id)
    except Exception:
        return None
    query: Dict[str, Any] = {"_id": oid}
    if user_id:
        query["user_id"] = user_id
    doc = db["travel_plans"].find_one(query)
    if not doc:
        return None
    doc["plan_id"] = str(doc.pop("_id"))
    return doc


def delete_saved_plan(plan_id: str, user_id: str) -> bool:
    """Delete a saved travel plan owned by user_id."""
    db = get_database()
    try:
        oid = ObjectId(plan_id)
    except Exception:
        return False
    res = db["travel_plans"].delete_one({"_id": oid, "user_id": user_id})
    return res.deleted_count > 0


def list_travel_history(user_id: str, limit: int = 25) -> List[Dict[str, Any]]:
    db = get_database()
    cursor = db["travel_history"].find({"user_id": user_id}).sort("searched_at", -1).limit(limit)
    items: List[Dict[str, Any]] = []
    for row in cursor:
        row["id"] = str(row.pop("_id"))
        items.append(row)
    return items
