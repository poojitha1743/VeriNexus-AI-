"""Real-time Weather & Geocoding integration via Open-Meteo APIs (no fake weather generation)."""

from datetime import date, timedelta
from typing import Any, Dict, List, Optional
import httpx

from backend.config import get_settings

WMO_WEATHER_CODES: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def geocode_location(location_name: str) -> Optional[Dict[str, Any]]:
    """Resolve city/destination name to coordinates using Open-Meteo Geocoding API."""
    if not location_name or not location_name.strip():
        return None
    settings = get_settings()
    try:
        with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS) as client:
            resp = client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": location_name.strip(), "count": 1, "language": "en", "format": "json"},
            )
            resp.raise_for_status()
            results = resp.json().get("results") or []
            if not results:
                return None
            top = results[0]
            return {
                "name": top.get("name", location_name),
                "country": top.get("country"),
                "admin1": top.get("admin1"),
                "latitude": top["latitude"],
                "longitude": top["longitude"],
                "timezone": top.get("timezone", "auto"),
            }
    except Exception as exc:
        print(f"Geocoding API unavailable for '{location_name}': {exc}")
        return None


def fetch_weather_for_dates(
    destination: str,
    departure_date: date,
    return_date: date,
    geo: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Retrieve live Open-Meteo forecast (<=16 days) or prior-year historical climate reference.

    Explicitly marks data_source='unavailable' when the external weather API cannot be reached.
    """
    settings = get_settings()
    resolved = geo or geocode_location(destination)
    if not resolved:
        return {
            "data_source": "unavailable",
            "location_resolved": destination,
            "summary": f"Could not geocode '{destination}' or reach the weather geocoding service.",
            "daily_forecast": [],
        }

    lat = resolved["latitude"]
    lon = resolved["longitude"]
    label = ", ".join(filter(None, [resolved.get("name"), resolved.get("country")]))
    today = date.today()
    max_forecast_date = today + timedelta(days=15)

    # Use live Open-Meteo Forecast API when trip falls inside the 16-day forecast window
    if departure_date <= max_forecast_date and return_date >= today:
        start_str = max(departure_date, today).isoformat()
        end_str = min(return_date, max_forecast_date).isoformat()
        try:
            with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS) as client:
                resp = client.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                        "timezone": "auto",
                        "start_date": start_str,
                        "end_date": end_str,
                    },
                )
                resp.raise_for_status()
                daily = resp.json().get("daily") or {}
                days = _parse_open_meteo_daily(daily)
                return {
                    "data_source": "api_live",
                    "location_resolved": label,
                    "summary": f"Live Open-Meteo forecast retrieved for {label} ({start_str} to {end_str}).",
                    "daily_forecast": days,
                }
        except Exception as exc:
            return {
                "data_source": "unavailable",
                "location_resolved": label,
                "summary": f"Live weather API request failed ({exc}). Weather forecast is currently unavailable.",
                "daily_forecast": [],
            }

    # For dates > 16 days ahead, fetch the exact same calendar window from last year's Open-Meteo Archive
    try:
        hist_start = departure_date.replace(year=today.year - 1 if departure_date.month <= today.month else today.year - 1)
        # Shift safely to previous year (handling Feb 29)
        try:
            hist_start = departure_date.replace(year=departure_date.year - 1)
        except ValueError:
            hist_start = departure_date.replace(year=departure_date.year - 1, day=28)
        span_days = (return_date - departure_date).days
        hist_end = hist_start + timedelta(days=span_days)
        if hist_end >= today:
            hist_start = hist_start.replace(year=hist_start.year - 1)
            hist_end = hist_start + timedelta(days=span_days)

        with httpx.Client(timeout=settings.API_TIMEOUT_SECONDS) as client:
            resp = client.get(
                "https://archive-api.open-meteo.com/v1/archive",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                    "timezone": "auto",
                    "start_date": hist_start.isoformat(),
                    "end_date": hist_end.isoformat(),
                },
            )
            resp.raise_for_status()
            daily = resp.json().get("daily") or {}
            days = _parse_open_meteo_daily(daily)
            return {
                "data_source": "historical_climate_reference",
                "location_resolved": label,
                "summary": (
                    f"Trip dates are beyond the 16-day live forecast window. Showing historical Open-Meteo climate "
                    f"data for {label} ({hist_start.isoformat()} to {hist_end.isoformat()}) as seasonal reference."
                ),
                "daily_forecast": days,
            }
    except Exception as exc:
        return {
            "data_source": "unavailable",
            "location_resolved": label,
            "summary": f"Weather service unavailable ({exc}). Cannot confirm forecast for {label}.",
            "daily_forecast": [],
        }


def _parse_open_meteo_daily(daily: Dict[str, Any]) -> List[Dict[str, Any]]:
    dates = daily.get("time") or []
    codes = daily.get("weather_code") or []
    tmax = daily.get("temperature_2m_max") or []
    tmin = daily.get("temperature_2m_min") or []
    precip = daily.get("precipitation_sum") or []
    wind = daily.get("wind_speed_10m_max") or []

    rows: List[Dict[str, Any]] = []
    for i, d_str in enumerate(dates):
        code = int(codes[i]) if i < len(codes) and codes[i] is not None else -1
        cond = WMO_WEATHER_CODES.get(code, "Variable conditions")
        p_mm = float(precip[i]) if i < len(precip) and precip[i] is not None else None
        t_hi = float(tmax[i]) if i < len(tmax) and tmax[i] is not None else None
        t_lo = float(tmin[i]) if i < len(tmin) and tmin[i] is not None else None
        w_kmh = float(wind[i]) if i < len(wind) and wind[i] is not None else None

        advisory = None
        if p_mm is not None and p_mm >= 10.0:
            advisory = "Heavy rain likely — prioritize indoor attractions and waterproof gear."
        elif t_hi is not None and t_hi >= 36.0:
            advisory = "High heat — schedule outdoor sightseeing early morning or evening."
        elif t_lo is not None and t_lo <= 5.0:
            advisory = "Cold temperatures — pack warm layers."

        rows.append(
            {
                "date": d_str,
                "condition": cond,
                "temp_min_c": t_lo,
                "temp_max_c": t_hi,
                "precipitation_mm": p_mm,
                "wind_kmh": w_kmh,
                "advisory": advisory,
            }
        )
    return rows
