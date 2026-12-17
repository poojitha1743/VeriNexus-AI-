"""Agent 3: Weather Intelligence Agent — fetches real Open-Meteo data and advises on activity adjustments."""

from datetime import date
from typing import Any, Dict, List

from backend.services.weather_service import fetch_weather_for_dates


def run_weather_intelligence_agent(planner_ctx: Dict[str, Any], geo: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Retrieve real weather forecast/climate data and generate weather-aware recommendations."""
    dest = planner_ctx["destination"]
    dep = date.fromisoformat(planner_ctx["departure_date"])
    ret = date.fromisoformat(planner_ctx["return_date"])

    raw = fetch_weather_for_dates(dest, dep, ret, geo=geo)
    days = raw.get("daily_forecast") or []

    concerns: List[str] = []
    adjustments: List[str] = []

    if raw["data_source"] == "unavailable":
        concerns.append("Real-time weather forecast is currently unavailable.")
        adjustments.append("Keep a flexible mix of indoor museums/dining and outdoor sightseeing; re-check local forecast 48h prior.")
    elif days:
        rainy_days = [d["date"] for d in days if (d.get("precipitation_mm") or 0) >= 5.0]
        hot_days = [d["date"] for d in days if (d.get("temp_max_c") or 0) >= 35.0]
        cold_days = [d["date"] for d in days if d.get("temp_min_c") is not None and d["temp_min_c"] <= 7.0]
        windy_days = [d["date"] for d in days if (d.get("wind_kmh") or 0) >= 35.0]

        if rainy_days:
            concerns.append(f"Notable rain expected on {len(rainy_days)} day(s): {', '.join(rainy_days[:3])}.")
            adjustments.append("Schedule museums, markets, and culinary tours on higher-precipitation days; carry compact rain gear.")
        if hot_days:
            concerns.append(f"High daytime temperatures (>=35°C) on {', '.join(hot_days[:3])}.")
            adjustments.append("Plan outdoor landmarks early (08:00–11:00) and reserve midday for indoor attractions or rest.")
        if cold_days:
            concerns.append(f"Chilly mornings/nights (<=7°C) on {', '.join(cold_days[:3])}.")
            adjustments.append("Pack thermal layers and plan warm indoor dining in the evenings.")
        if windy_days:
            concerns.append(f"Strong winds (>=35 km/h) expected on {', '.join(windy_days[:3])}.")
            adjustments.append("Check boat/ferry or high-altitude cable car advisories before departure.")

        if not concerns:
            concerns.append("No severe weather alerts detected across the retrieved window.")
            adjustments.append("Conditions look favorable for walking tours and outdoor sightseeing.")

    return {
        "data_source": raw["data_source"],
        "location_resolved": raw["location_resolved"],
        "summary": raw["summary"],
        "concerns": concerns,
        "recommended_activity_adjustments": adjustments,
        "daily_forecast": days,
    }
