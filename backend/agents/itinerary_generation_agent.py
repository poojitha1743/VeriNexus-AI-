"""Agent 6: Itinerary Generation Agent — builds a realistic day-wise schedule from structured agent outputs."""

import json
from datetime import date, timedelta
from typing import Any, Dict, List

from backend.services.llm_service import generate_structured_json


def run_itinerary_generation_agent(
    planner_ctx: Dict[str, Any],
    research_ctx: Dict[str, Any],
    weather_ctx: Dict[str, Any],
    transport_ctx: Dict[str, Any],
    budget_ctx: Dict[str, Any],
) -> Dict[str, Any]:
    """Combine destination research, weather, transport, and budget into a day-by-day itinerary."""
    days = int(planner_ctx["duration_days"])
    dep_date = date.fromisoformat(planner_ctx["departure_date"])
    destination = research_ctx["destination_summary"]["name"]
    attractions = research_ctx.get("attractions") or []
    forecast_days = weather_ctx.get("daily_forecast") or []
    currency = planner_ctx.get("currency", "USD")
    daily_budget_target = round(
        (budget_ctx["estimated_total_cost"] - _transport_total(budget_ctx)) / max(days, 1),
        2,
    )

    # Attempt LLM itinerary synthesis grounded strictly in retrieved attractions & weather
    llm_input = {
        "destination": destination,
        "duration_days": days,
        "departure_date": planner_ctx["departure_date"],
        "interests": planner_ctx.get("interests"),
        "travel_style": planner_ctx.get("travel_style"),
        "currency": currency,
        "daily_non_transport_budget_target": daily_budget_target,
        "attractions": attractions,
        "weather_summary": weather_ctx.get("summary"),
        "weather_concerns": weather_ctx.get("concerns"),
        "daily_forecast": forecast_days,
        "transport_summary": transport_ctx.get("summary"),
    }
    system_prompt = (
        "You are the Itinerary Generation Agent in VeriNexus AI. "
        "Create a realistic day-wise travel itinerary for EXACTLY `duration_days` days using the provided attractions, "
        "weather forecast, and daily budget target. Avoid unrealistic cross-city rushing. "
        "Return JSON with keys: `trip_title` (string), `travel_tips` (list of 4-5 strings), and `itinerary` "
        "(list of `duration_days` objects, each with `day_number` (int 1..N), `date` (YYYY-MM-DD), `theme` (string), "
        "`weather_note` (string), `places_to_visit` (list of strings), `estimated_daily_expense` (number), "
        "`transportation_suggestion` (string), and `activities` (list of 3 objects with `time_slot`, `place`, "
        "`description`, `duration`, `estimated_cost`, `transport_note`))."
    )
    ai_data, provider = generate_structured_json(
        system_prompt=system_prompt,
        user_prompt=json.dumps(llm_input, default=str),
    )

    itinerary: List[Dict[str, Any]] = []
    travel_tips: List[str] = []
    trip_title = f"{days}-Day {planner_ctx['travel_style']} Escape to {destination}"

    if ai_data and isinstance(ai_data.get("itinerary"), list) and len(ai_data["itinerary"]) == days:
        trip_title = str(ai_data.get("trip_title") or trip_title)
        travel_tips = [str(t) for t in (ai_data.get("travel_tips") or [])][:6]
        for idx, day_obj in enumerate(ai_data["itinerary"]):
            d_str = (dep_date + timedelta(days=idx)).isoformat()
            raw_acts = day_obj.get("activities") or []
            norm_acts = []
            for act in raw_acts:
                if not isinstance(act, dict):
                    continue
                norm_acts.append(
                    {
                        "time_slot": str(act.get("time_slot") or "Daytime"),
                        "place": str(act.get("place") or destination),
                        "description": str(act.get("description") or "Explore local area."),
                        "duration": str(act.get("duration") or "2 hours"),
                        "estimated_cost": float(act.get("estimated_cost") or 0.0),
                        "transport_note": str(act.get("transport_note") or "Walk or local transit"),
                    }
                )
            if not norm_acts:
                norm_acts = _fallback_activities_for_day(idx, attractions, destination, daily_budget_target)
            itinerary.append(
                {
                    "day_number": idx + 1,
                    "date": str(day_obj.get("date") or d_str),
                    "theme": str(day_obj.get("theme") or f"Day {idx + 1}: Exploring {destination}"),
                    "weather_note": str(day_obj.get("weather_note") or _weather_note_for_day(idx, forecast_days, weather_ctx)),
                    "places_to_visit": [str(p) for p in (day_obj.get("places_to_visit") or [a["place"] for a in norm_acts])],
                    "activities": norm_acts,
                    "estimated_daily_expense": round(float(day_obj.get("estimated_daily_expense") or daily_budget_target), 2),
                    "transportation_suggestion": str(day_obj.get("transportation_suggestion") or _transport_suggestion(idx, days, transport_ctx)),
                }
            )

    # Deterministic structured itinerary fallback
    if not itinerary:
        itinerary = _build_deterministic_itinerary(
            days=days,
            dep_date=dep_date,
            destination=destination,
            attractions=attractions,
            forecast_days=forecast_days,
            weather_ctx=weather_ctx,
            transport_ctx=transport_ctx,
            daily_budget_target=daily_budget_target,
        )

    if not travel_tips:
        travel_tips = [
            "Keep digital and offline copies of IDs, bookings, and local emergency numbers.",
            "Confirm opening hours and ticket slots for major landmarks 24–48 hours in advance.",
            "Use local public transit or pre-booked cabs during peak rush hours.",
            weather_ctx["recommended_activity_adjustments"][0]
            if weather_ctx.get("recommended_activity_adjustments")
            else "Check local weather updates before morning departures.",
        ]

    return {
        "trip_title": trip_title,
        "itinerary": itinerary,
        "travel_tips": travel_tips,
        "llm_provider": provider,
    }


def _transport_total(budget_ctx: Dict[str, Any]) -> float:
    for cat in budget_ctx.get("categories") or []:
        if cat["category"] == "Transportation":
            return float(cat["estimated_amount"])
    return 0.0


def _weather_note_for_day(idx: int, forecast_days: List[Dict[str, Any]], weather_ctx: Dict[str, Any]) -> str:
    if idx < len(forecast_days):
        fd = forecast_days[idx]
        t_range = (
            f"{fd['temp_min_c']}°C – {fd['temp_max_c']}°C"
            if fd.get("temp_min_c") is not None and fd.get("temp_max_c") is not None
            else "temp N/A"
        )
        prefix = "[Live]" if weather_ctx.get("data_source") == "api_live" else "[Climate Ref]"
        adv = f" ({fd['advisory']})" if fd.get("advisory") else ""
        return f"{prefix} {fd['condition']}, {t_range}{adv}"
    return "Forecast unavailable for this date — verify locally before departure."


def _transport_suggestion(idx: int, total_days: int, transport_ctx: Dict[str, Any]) -> str:
    opts = transport_ctx.get("options") or []
    rec = next((o for o in opts if o.get("is_recommended")), opts[0] if opts else None)
    if idx == 0 and rec:
        return f"Arrival leg via {rec['mode']} ({rec['estimated_duration']}); local cab/metro to accommodation."
    if idx == total_days - 1 and rec:
        return f"Local transit to terminal/station; return via {rec['mode']}."
    return "Walkable neighborhood clusters paired with local metro/rideshare for longer hops."


def _fallback_activities_for_day(
    day_idx: int,
    attractions: List[Dict[str, Any]],
    destination: str,
    daily_budget_target: float,
) -> List[Dict[str, Any]]:
    if attractions:
        a1 = attractions[(day_idx * 2) % len(attractions)]
        a2 = attractions[(day_idx * 2 + 1) % len(attractions)]
    else:
        a1 = {"name": f"{destination} Historic Quarter", "description": "Explore main heritage sights.", "estimated_duration_hours": 2.5}
        a2 = {"name": f"{destination} Local Market", "description": "Sample regional cuisine and crafts.", "estimated_duration_hours": 2.0}

    morning_cost = round(daily_budget_target * 0.28, 2)
    afternoon_cost = round(daily_budget_target * 0.32, 2)
    evening_cost = round(daily_budget_target * 0.40, 2)

    return [
        {
            "time_slot": "Morning (09:00 – 12:00)",
            "place": a1["name"],
            "description": a1["description"],
            "duration": f"{a1.get('estimated_duration_hours', 2.5)} hours",
            "estimated_cost": morning_cost,
            "transport_note": "Arrive early by metro or local cab to beat crowds.",
        },
        {
            "time_slot": "Afternoon (13:30 – 17:00)",
            "place": a2["name"] if a2["name"] != a1["name"] else f"{destination} Cultural District",
            "description": a2["description"] if a2["name"] != a1["name"] else "Guided neighborhood walk and museum visit.",
            "duration": f"{a2.get('estimated_duration_hours', 2.5)} hours",
            "estimated_cost": afternoon_cost,
            "transport_note": "Short transit hop from morning stop.",
        },
        {
            "time_slot": "Evening (18:30 – 21:00)",
            "place": f"{destination} Culinary & Waterfront/Plaza Area",
            "description": "Local dinner experience, evening promenade, and cultural relaxation.",
            "duration": "2.5 hours",
            "estimated_cost": evening_cost,
            "transport_note": "Walkable dining area; rideshare back to stay.",
        },
    ]


def _build_deterministic_itinerary(
    days: int,
    dep_date: date,
    destination: str,
    attractions: List[Dict[str, Any]],
    forecast_days: List[Dict[str, Any]],
    weather_ctx: Dict[str, Any],
    transport_ctx: Dict[str, Any],
    daily_budget_target: float,
) -> List[Dict[str, Any]]:
    themes = [
        "Arrival & Core Landmarks",
        "Heritage, Culture & Local Flavors",
        "Nature, Scenic Views & Hidden Gems",
        "Immersive Neighborhoods & Markets",
        "Leisure Exploration & Departure",
    ]
    result: List[Dict[str, Any]] = []
    for idx in range(days):
        d_str = (dep_date + timedelta(days=idx)).isoformat()
        acts = _fallback_activities_for_day(idx, attractions, destination, daily_budget_target)
        places = list(dict.fromkeys(a["place"] for a in acts))
        theme = themes[0] if idx == 0 else (themes[-1] if idx == days - 1 else themes[idx % len(themes)])
        result.append(
            {
                "day_number": idx + 1,
                "date": d_str,
                "theme": f"Day {idx + 1}: {theme}",
                "weather_note": _weather_note_for_day(idx, forecast_days, weather_ctx),
                "places_to_visit": places,
                "activities": acts,
                "estimated_daily_expense": daily_budget_target,
                "transportation_suggestion": _transport_suggestion(idx, days, transport_ctx),
            }
        )
    return result
