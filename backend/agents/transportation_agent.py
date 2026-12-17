"""Agent 4: Transportation Agent — evaluates real routes and compares travel modes transparently."""

from typing import Any, Dict, Optional

from backend.services.transport_service import evaluate_transport_options


def run_transportation_agent(planner_ctx: Dict[str, Any], dest_geo: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Compare available travel modes or skip cleanly when starting location is absent/same-city."""
    flags = planner_ctx.get("workflow_flags") or {}
    if not flags.get("run_transportation", True):
        return {
            "origin": planner_ctx.get("starting_location"),
            "destination": planner_ctx["destination"],
            "distance_km": None,
            "skipped": True,
            "summary": (
                "Inter-city transportation comparison skipped because no distinct starting location was provided. "
                "Local transit suggestions are included in the daily itinerary."
            ),
            "disclaimer": "Estimates are for planning only; no tickets are booked or reserved.",
            "options": [],
        }

    result = evaluate_transport_options(
        origin=planner_ctx.get("starting_location") or "",
        destination=planner_ctx["destination"],
        travelers=planner_ctx["travelers"],
        currency=planner_ctx["currency"],
        preferred_mode=planner_ctx.get("preferred_transportation", "Any"),
        dest_geo=dest_geo,
    )
    result["disclaimer"] = "Estimates are for planning only; no tickets are booked or reserved."
    return result
