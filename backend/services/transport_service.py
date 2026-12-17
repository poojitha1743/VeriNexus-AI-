"""Transportation routing & distance calculations using OSRM API + Haversine formulas."""

import math
from typing import Any, Dict, List, Optional
import httpx

from backend.config import get_settings
from backend.services.weather_service import geocode_location


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two coordinates."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


def fetch_osrm_driving_route(
    orig_lat: float,
    orig_lon: float,
    dest_lat: float,
    dest_lon: float,
) -> Optional[Dict[str, Any]]:
    """Query OSRM public routing server for real road distance and driving duration."""
    settings = get_settings()
    try:
        url = f"https://router.project-osrm.org/route/v1/driving/{orig_lon},{orig_lat};{dest_lon},{dest_lat}"
        with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS) as client:
            resp = client.get(url, params={"overview": "false"})
            if resp.status_code == 200:
                routes = resp.json().get("routes") or []
                if routes:
                    r0 = routes[0]
                    return {
                        "distance_km": round(r0["distance"] / 1000.0, 1),
                        "duration_hours": round(r0["duration"] / 3600.0, 1),
                        "data_source": "osrm_live_route",
                    }
    except Exception:
        pass
    return None


def _format_hours(hours: float) -> str:
    h = int(hours)
    m = int(round((hours - h) * 60))
    return f"{h}h {m:02d}m"


def evaluate_transport_options(
    origin: str,
    destination: str,
    travelers: int,
    currency: str,
    preferred_mode: str,
    dest_geo: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compare Flight, Train, Bus, and Road travel options grounded in real geocoding & OSRM routing."""
    if not origin or not origin.strip():
        return {
            "origin": None,
            "destination": destination,
            "distance_km": None,
            "skipped": True,
            "summary": "No starting location provided; inter-city transport comparison skipped (local transit guidance included in itinerary).",
            "options": [],
        }

    orig_geo = geocode_location(origin)
    d_geo = dest_geo or geocode_location(destination)
    if not orig_geo or not d_geo:
        return {
            "origin": origin,
            "destination": destination,
            "distance_km": None,
            "skipped": False,
            "summary": f"Could not geocode '{origin}' or '{destination}' to compute exact route distances.",
            "options": [],
        }

    air_km = haversine_km(orig_geo["latitude"], orig_geo["longitude"], d_geo["latitude"], d_geo["longitude"])
    osrm = fetch_osrm_driving_route(
        orig_geo["latitude"], orig_geo["longitude"], d_geo["latitude"], d_geo["longitude"]
    )
    road_km = osrm["distance_km"] if osrm else round(air_km * 1.22, 1)
    road_hours = osrm["duration_hours"] if osrm else round(road_km / 65.0, 1)
    road_source = osrm["data_source"] if osrm else "computed_estimate"

    # Currency multiplier relative to USD baseline so estimates scale sensibly for INR/EUR/GBP
    mult = {"INR": 84.0, "EUR": 0.92, "GBP": 0.79, "USD": 1.0}.get(currency.upper(), 1.0)
    pref = (preferred_mode or "Any").lower()

    options: List[Dict[str, Any]] = []

    # Flight option (meaningful for distances > 250 km)
    if air_km >= 250:
        flight_hrs = round((air_km / 750.0) + 2.0, 1)  # includes airport buffer
        flight_cost_per_person = round((65.0 + air_km * 0.11) * 2 * mult, 2)  # round-trip estimate
        options.append(
            {
                "mode": "Flight",
                "provider_or_route": f"Round-trip air corridor ({orig_geo['name']} -> {d_geo['name']}, ~{air_km} km direct)",
                "estimated_duration": f"{_format_hours(flight_hrs)} each way (incl. airport transit)",
                "estimated_cost_total": round(flight_cost_per_person * travelers, 2),
                "currency": currency.upper(),
                "data_source": "computed_estimate",
                "is_recommended": pref == "flight" or (pref == "any" and air_km > 650),
                "notes": "Estimated round-trip economy fare based on great-circle distance. Live airline API not connected; no tickets booked.",
            }
        )

    # Train option (feasible when distance <= 2500 km and overland plausible)
    if air_km <= 2500:
        train_hrs = round(road_km / 72.0, 1)
        train_cost_pp = round((18.0 + road_km * 0.045) * 2 * mult, 2)
        options.append(
            {
                "mode": "Train",
                "provider_or_route": f"Intercity Rail Corridor ({orig_geo['name']} <-> {d_geo['name']})",
                "estimated_duration": f"{_format_hours(train_hrs)} each way",
                "estimated_cost_total": round(train_cost_pp * travelers, 2),
                "currency": currency.upper(),
                "data_source": "computed_estimate",
                "is_recommended": pref == "train" or (pref == "any" and 180 <= air_km <= 650),
                "notes": "Estimated round-trip rail fare. Check national rail operator for live seat availability.",
            }
        )

    # Bus & Road options only when OSRM confirms a drivable road route or distance <= 1200 km
    if osrm is not None or air_km <= 1200:
        bus_hrs = round(road_km / 52.0, 1)
        bus_cost_pp = round((12.0 + road_km * 0.032) * 2 * mult, 2)
        options.append(
            {
                "mode": "Bus",
                "provider_or_route": f"Express Coach ({orig_geo['name']} <-> {d_geo['name']}, {road_km} km road)",
                "estimated_duration": f"{_format_hours(bus_hrs)} each way",
                "estimated_cost_total": round(bus_cost_pp * travelers, 2),
                "currency": currency.upper(),
                "data_source": road_source,
                "is_recommended": pref == "bus",
                "notes": f"Road distance via {road_source}; fare is an estimate.",
            }
        )

        car_cost_total = round((road_km * 0.16 * 2 + 25.0) * mult, 2)
        options.append(
            {
                "mode": "Road / Car",
                "provider_or_route": f"Self-drive / Cab ({road_km} km each way)",
                "estimated_duration": f"{_format_hours(road_hours)} each way",
                "estimated_cost_total": car_cost_total,
                "currency": currency.upper(),
                "data_source": road_source,
                "is_recommended": pref in ("car", "road") or (pref == "any" and air_km < 180),
                "notes": "Fuel/toll estimate per vehicle; driving time from OSRM live route when available.",
            }
        )

    if options and not any(o["is_recommended"] for o in options):
        options[0]["is_recommended"] = True

    return {
        "origin": orig_geo["name"],
        "destination": d_geo["name"],
        "distance_km": air_km,
        "skipped": False,
        "summary": f"Computed {len(options)} travel option(s) between {orig_geo['name']} and {d_geo['name']} (~{air_km} km direct).",
        "options": options,
    }
