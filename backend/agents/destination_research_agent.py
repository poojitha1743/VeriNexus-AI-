"""Agent 2: Destination Research Agent — discovers real attractions and curates interest-based recommendations."""

import json
from typing import Any, Dict, List

from backend.services.llm_service import generate_structured_json
from backend.services.places_service import (
    fetch_destination_overview,
    fetch_destination_web_highlights,
    fetch_nearby_attractions_wiki,
)
from backend.services.weather_service import geocode_location


def run_destination_research_agent(planner_ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Research destination coordinates, overview, and attractions matching user interests."""
    destination = planner_ctx["destination"]
    interests = planner_ctx.get("interests") or ["sightseeing"]
    travel_style = planner_ctx.get("travel_style", "Balanced")
    currency = planner_ctx.get("currency", "USD")

    geo = geocode_location(destination)
    overview = fetch_destination_overview(geo["name"] if geo else destination)

    wiki_places: List[Dict[str, Any]] = []
    if geo:
        wiki_places = fetch_nearby_attractions_wiki(geo["latitude"], geo["longitude"], limit=10)

    web_highlights = fetch_destination_web_highlights(destination, interests)

    # Use Groq/Gemini to structure and filter retrieved evidence by user interests
    llm_payload = {
        "destination": destination,
        "resolved_location": geo,
        "wikipedia_overview": overview,
        "wikipedia_nearby_places": wiki_places,
        "web_search_snippets": web_highlights,
        "user_interests": interests,
        "travel_style": travel_style,
        "currency": currency,
    }
    system_prompt = (
        "You are the Destination Research Agent in VeriNexus AI. "
        "Using ONLY the retrieved location, Wikipedia, and web search evidence provided, recommend 5 to 8 real "
        "attractions/experiences in the destination aligned with user_interests. "
        "Return JSON with keys: "
        "`overview` (string), "
        "`best_match_reasons` (list of 2-3 strings), "
        "`attractions` (list of objects with `name`, `category`, `description`, `why_recommended`, "
        "`estimated_duration_hours` (number), `estimated_entry_cost` (number in requested currency), `source`, `url`). "
        "Never invent fake places."
    )
    ai_data, provider = generate_structured_json(
        system_prompt=system_prompt,
        user_prompt=json.dumps(llm_payload, default=str),
    )

    attractions: List[Dict[str, Any]] = []
    best_match_reasons: List[str] = []
    final_overview = overview or f"{destination} offers cultural landmarks, local dining, and diverse experiences."

    if ai_data and isinstance(ai_data.get("attractions"), list) and ai_data["attractions"]:
        final_overview = str(ai_data.get("overview") or final_overview)
        best_match_reasons = [str(r) for r in (ai_data.get("best_match_reasons") or [])][:4]
        for item in ai_data["attractions"][:8]:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            attractions.append(
                {
                    "name": str(item["name"]),
                    "category": str(item.get("category") or interests[0].title()),
                    "description": str(item.get("description") or "Popular local attraction."),
                    "why_recommended": str(item.get("why_recommended") or f"Matches your interest in {', '.join(interests[:2])}."),
                    "estimated_duration_hours": float(item.get("estimated_duration_hours") or 2.0),
                    "estimated_entry_cost": float(item.get("estimated_entry_cost") or 0.0),
                    "source": str(item.get("source") or "ai_curated_from_search"),
                    "url": item.get("url"),
                }
            )

    # Deterministic grounded fallback built directly from Wikipedia GeoSearch & DuckDuckGo
    if not attractions:
        for wp in wiki_places[:6]:
            attractions.append(
                {
                    "name": wp["name"],
                    "category": interests[0].title() if interests else "Landmark",
                    "description": f"Notable point of interest near {geo['name'] if geo else destination} ({int(wp.get('distance_m', 0))}m from center).",
                    "why_recommended": f"Verified landmark matching {travel_style.lower()} itinerary.",
                    "estimated_duration_hours": 2.0,
                    "estimated_entry_cost": 0.0,
                    "source": "wikipedia_geosearch",
                    "url": wp.get("url"),
                }
            )
        for ws in web_highlights[: max(0, 6 - len(attractions))]:
            if ws.get("title"):
                attractions.append(
                    {
                        "name": ws["title"][:80],
                        "category": "Local Experience",
                        "description": (ws.get("body") or "Discovered via web search.")[:200],
                        "why_recommended": f"Matches search for {', '.join(interests[:2])}.",
                        "estimated_duration_hours": 2.0,
                        "estimated_entry_cost": 0.0,
                        "source": "duckduckgo_search",
                        "url": ws.get("url") or ws.get("href"),
                    }
                )

    if not best_match_reasons:
        best_match_reasons = [
            f"Discovered {len(attractions)} verified attractions and local highlights for {destination}.",
            f"Tailored toward {', '.join(interests[:3])} with a {travel_style.lower()} pace.",
        ]

    data_sources = sorted({a["source"] for a in attractions}) or ["fallback"]
    return {
        "geo": geo,
        "destination_summary": {
            "name": geo["name"] if geo else destination,
            "country": geo.get("country") if geo else None,
            "latitude": geo.get("latitude") if geo else None,
            "longitude": geo.get("longitude") if geo else None,
            "overview": final_overview,
            "best_match_reasons": best_match_reasons,
        },
        "attractions": attractions,
        "llm_provider": provider,
        "data_source": ", ".join(data_sources),
        "summary": f"Found {len(attractions)} attractions for {geo['name'] if geo else destination}.",
    }
