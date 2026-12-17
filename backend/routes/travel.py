"""Multi-Agent Travel Planning and MongoDB persistence API routes."""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from backend.controllers import travel_controller
from backend.middleware.auth import get_current_user, get_optional_user
from backend.models.schemas import SaveTravelPlanRequest, TravelPlanResponse, TravelPreferencesRequest

router = APIRouter(prefix="/api/travel", tags=["Travel Planning"])


@router.post("/plan", response_model=TravelPlanResponse)
def create_travel_plan(payload: TravelPreferencesRequest, user=Depends(get_optional_user)):
    return travel_controller.generate_plan(payload, user=user)


@router.post("/plan/stream")
def stream_travel_plan(payload: TravelPreferencesRequest, user=Depends(get_optional_user)):
    return StreamingResponse(
        travel_controller.stream_plan_events(payload, user=user),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/plans", status_code=201)
def save_travel_plan(payload: SaveTravelPlanRequest, user=Depends(get_current_user)):
    return travel_controller.save_plan(payload, user=user)


@router.get("/plans")
def list_saved_plans(user=Depends(get_current_user)):
    return travel_controller.list_plans(user=user)


@router.get("/plans/{plan_id}")
def get_saved_plan(plan_id: str, user=Depends(get_current_user)):
    return travel_controller.get_plan(plan_id=plan_id, user=user)


@router.delete("/plans/{plan_id}")
def delete_saved_plan(plan_id: str, user=Depends(get_current_user)):
    return travel_controller.delete_plan(plan_id=plan_id, user=user)


@router.get("/history")
def list_travel_history(user=Depends(get_current_user)):
    return travel_controller.list_history(user=user)


@router.get("/destinations")
def list_destinations():
    return travel_controller.list_destinations()
