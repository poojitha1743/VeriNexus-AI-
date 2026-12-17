"""Agent 1: Travel Planner Agent — parses preferences, detects missing info, and builds execution plan."""

from typing import Any, Dict, List
from backend.models.schemas import TravelPreferencesRequest


def run_travel_planner_agent(preferences: TravelPreferencesRequest) -> Dict[str, Any]:
    """Extract structured travel parameters, identify gaps, and decide which downstream agents are needed."""
    duration_days = (preferences.return_date - preferences.departure_date).days + 1
    missing_info: List[str] = []

    origin = (preferences.starting_location or "").strip()
    dest = preferences.destination.strip()

    if not origin:
        missing_info.append(
            "Starting location was not specified; inter-city transport comparison will be skipped (local transit guidance included)."
        )
    if not preferences.interests:
        missing_info.append("No specific interests selected; defaulting to general sightseeing, local food, and culture.")

    same_city = bool(origin and origin.lower() == dest.lower())
    run_transportation = bool(origin and not same_city)

    if same_city:
        missing_info.append(
            f"Starting location and destination are both '{dest}'; inter-city transport skipped in favor of local transit."
        )

    per_person_per_day = round(preferences.total_budget / max(preferences.travelers * duration_days, 1), 2)

    return {
        "destination": dest,
        "starting_location": origin or None,
        "departure_date": preferences.departure_date.isoformat(),
        "return_date": preferences.return_date.isoformat(),
        "duration_days": duration_days,
        "travelers": preferences.travelers,
        "total_budget": preferences.total_budget,
        "currency": preferences.currency.upper(),
        "per_person_per_day_budget": per_person_per_day,
        "travel_style": preferences.travel_style,
        "interests": preferences.interests or ["sightseeing", "food", "culture"],
        "preferred_transportation": preferences.preferred_transportation,
        "notes": preferences.notes or "",
        "missing_information": missing_info,
        "workflow_flags": {
            "run_destination_research": True,
            "run_weather_intelligence": True,
            "run_transportation": run_transportation,
            "run_budget_optimization": True,
            "run_itinerary_generation": True,
            "run_travel_validation": True,
        },
        "summary": (
            f"Planned {duration_days}-day {preferences.travel_style.lower()} trip to {dest} for "
            f"{preferences.travelers} traveler(s) with budget {preferences.currency.upper()} {preferences.total_budget:,.0f}."
        ),
    }
