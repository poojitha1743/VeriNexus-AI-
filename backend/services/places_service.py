"""Destination and attraction discovery via Wikipedia GeoSearch, OpenStreetMap, and DuckDuckGo."""

from typing import Any, Dict, List, Optional
import httpx

from backend.config import get_settings
from backend.services.search_service import search_claim


WIKI_HEADERS = {"User-Agent": "VeriNexusTravelPlanner/2.0 (https://github.com/verinexus-ai; travel@verinexus.local)"}


def fetch_destination_overview(destination: str) -> Optional[str]:
    """Fetch factual destination summary from Wikipedia REST API."""
    settings = get_settings()
    try:
        slug = destination.strip().replace(" ", "_")
        with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS, headers=WIKI_HEADERS) as client:
            resp = client.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}")
            if resp.status_code == 200:
                extract = resp.json().get("extract")
                if extract:
                    return extract[:480]
    except Exception:
        pass
    return None


def fetch_nearby_attractions_wiki(lat: float, lon: float, limit: int = 10) -> List[Dict[str, Any]]:
    """Query Wikipedia GeoSearch API for real landmarks/attractions near destination coordinates."""
    settings = get_settings()
    try:
        with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS, headers=WIKI_HEADERS) as client:
            resp = client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "geosearch",
                    "gscoord": f"{lat}|{lon}",
                    "gsradius": 10000,
                    "gslimit": limit,
                    "format": "json",
                },
            )
            resp.raise_for_status()
            items = resp.json().get("query", {}).get("geosearch", [])
            return [
                {
                    "name": item["title"],
                    "distance_m": item.get("dist", 0),
                    "url": f"https://en.wikipedia.org/?curid={item['pageid']}",
                    "source": "wikipedia_geosearch",
                }
                for item in items
                if item.get("title")
            ]
    except Exception as exc:
        print(f"Wikipedia GeoSearch unavailable: {exc}")
        return []


def fetch_destination_web_highlights(destination: str, interests: List[str]) -> List[Dict[str, str]]:
    """Search real travel attractions and local experiences using DuckDuckGo."""
    interest_str = " ".join(interests[:3]) if interests else "tourist attractions"
    query = f"top things to do in {destination} {interest_str}"
    return search_claim(query, max_results=6)
