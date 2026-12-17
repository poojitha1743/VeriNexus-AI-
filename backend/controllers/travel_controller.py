"""Travel planning controller coordinating orchestrator runs and MongoDB persistence."""

import json
import queue
import threading
from typing import Any, Dict, Generator, Optional

from fastapi import HTTPException, status

from backend.agents.orchestrator import run_travel_orchestrator
from backend.database import get_database
from backend.models.schemas import SaveTravelPlanRequest, TravelPlanResponse, TravelPreferencesRequest
from backend.services import travel_plan_service


def generate_plan(
    preferences: TravelPreferencesRequest,
    user: Optional[Dict[str, Any]] = None,
) -> TravelPlanResponse:
    plan = run_travel_orchestrator(preferences)
    if user:
        try:
            travel_plan_service.record_search_history(
                user_id=user["id"],
                preferences=preferences.model_dump(mode="json"),
                trip_title=plan.trip_title,
            )
            get_database()["users"].update_one(
                {"email": user["email"]},
                {"$set": {"preferences": preferences.model_dump(mode="json")}},
            )
        except Exception:
            pass
    return plan


def stream_plan_events(
    preferences: TravelPreferencesRequest,
    user: Optional[Dict[str, Any]] = None,
) -> Generator[str, None, None]:
    """Run multi-agent orchestrator in a background thread and yield SSE progress events."""
    q: queue.Queue = queue.Queue()

    def _worker():
        try:
            plan = run_travel_orchestrator(preferences, on_event=lambda evt: q.put(evt))
            if user:
                try:
                    travel_plan_service.record_search_history(
                        user_id=user["id"],
                        preferences=preferences.model_dump(mode="json"),
                        trip_title=plan.trip_title,
                    )
                except Exception:
                    pass
        except Exception as exc:
            q.put({"type": "error", "detail": str(exc)})
        finally:
            q.put(None)

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()

    while True:
        item = q.get()
        if item is None:
            break
        yield f"data: {json.dumps(item, default=str)}\n\n"


def save_plan(req: SaveTravelPlanRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    return travel_plan_service.save_travel_plan(
        user_id=user["id"],
        plan_dict=req.plan.model_dump(mode="json"),
        custom_title=req.custom_title,
    )


def list_plans(user: Dict[str, Any]) -> list:
    return travel_plan_service.list_saved_plans(user_id=user["id"])


def get_plan(plan_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    plan = travel_plan_service.get_saved_plan(plan_id=plan_id, user_id=user["id"])
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Travel plan not found.")
    return plan


def delete_plan(plan_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    ok = travel_plan_service.delete_saved_plan(plan_id=plan_id, user_id=user["id"])
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Travel plan not found.")
    return {"deleted": True, "plan_id": plan_id}


def list_history(user: Dict[str, Any]) -> list:
    return travel_plan_service.list_travel_history(user_id=user["id"])


def list_destinations() -> list:
    db = get_database()
    docs = list(db["destinations"].find().sort("updated_at", -1).limit(30))
    for d in docs:
        d["id"] = str(d.pop("_id"))
    return docs
