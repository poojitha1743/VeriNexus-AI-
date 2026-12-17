"""Central Multi-Agent Orchestrator coordinating all 7 VeriNexus travel planning agents."""

import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from backend.agents.budget_optimization_agent import run_budget_optimization_agent
from backend.agents.destination_research_agent import run_destination_research_agent
from backend.agents.itinerary_generation_agent import run_itinerary_generation_agent
from backend.agents.travel_planner_agent import run_travel_planner_agent
from backend.agents.travel_validation_agent import run_travel_validation_agent
from backend.agents.transportation_agent import run_transportation_agent
from backend.agents.weather_intelligence_agent import run_weather_intelligence_agent
from backend.models.schemas import TravelPlanResponse, TravelPreferencesRequest

EventCallback = Optional[Callable[[Dict[str, Any]], None]]

AGENT_DEFINITIONS = [
    ("travel_planner", "Travel Planner Agent", "Understanding preferences & validating dates/budget"),
    ("destination_research", "Destination Research Agent", "Discovering attractions & local experiences"),
    ("weather_intelligence", "Weather Intelligence Agent", "Checking Open-Meteo weather forecast"),
    ("transportation", "Transportation Agent", "Evaluating routes & travel options"),
    ("budget_optimization", "Budget Optimization Agent", "Calculating categorized expenses"),
    ("itinerary_generation", "Itinerary Generation Agent", "Building day-wise travel schedule"),
    ("travel_validation", "Travel Validation Agent", "Auditing itinerary & factual grounding"),
]


def _emit(cb: EventCallback, payload: Dict[str, Any]) -> None:
    if cb is not None:
        cb(payload)


def run_travel_orchestrator(
    preferences: TravelPreferencesRequest,
    on_event: EventCallback = None,
) -> TravelPlanResponse:
    """Execute the 7-agent travel planning workflow via structured state handoffs."""
    activities: List[Dict[str, Any]] = [
        {
            "agent_id": aid,
            "agent_name": name,
            "status": "pending",
            "summary": desc,
            "duration_ms": None,
            "data_source": None,
        }
        for aid, name, desc in AGENT_DEFINITIONS
    ]
    _emit(on_event, {"type": "init", "agents": activities})

    def _run_step(idx: int, fn, data_source_fn=None) -> Any:
        aid, name, _ = AGENT_DEFINITIONS[idx]
        activities[idx]["status"] = "running"
        _emit(on_event, {"type": "agent_update", "agent": dict(activities[idx]), "agents": [dict(a) for a in activities]})
        t0 = time.perf_counter()
        result = fn()
        elapsed = int((time.perf_counter() - t0) * 1000)

        status = "skipped" if isinstance(result, dict) and result.get("skipped") else "completed"
        activities[idx]["status"] = status
        activities[idx]["duration_ms"] = elapsed
        if isinstance(result, dict):
            activities[idx]["summary"] = result.get("summary") or activities[idx]["summary"]
            activities[idx]["data_source"] = (
                data_source_fn(result) if data_source_fn else result.get("data_source")
            )
        _emit(on_event, {"type": "agent_update", "agent": dict(activities[idx]), "agents": [dict(a) for a in activities]})
        return result

    # 1. Travel Planner Agent
    planner_ctx = _run_step(0, lambda: run_travel_planner_agent(preferences), lambda _: "validated_input")

    # 2. Destination Research Agent
    research_ctx = _run_step(1, lambda: run_destination_research_agent(planner_ctx))
    dest_geo = research_ctx.get("geo")

    # 3. Weather Intelligence Agent
    weather_ctx = _run_step(2, lambda: run_weather_intelligence_agent(planner_ctx, geo=dest_geo))

    # 4. Transportation Agent (skips cleanly when starting location is absent/same-city)
    transport_ctx = _run_step(3, lambda: run_transportation_agent(planner_ctx, dest_geo=dest_geo))

    # 5. Budget Optimization Agent
    budget_ctx = _run_step(
        4,
        lambda: run_budget_optimization_agent(planner_ctx, transport_ctx, research_ctx),
        lambda r: "over_budget" if r.get("exceeds_budget") else "within_budget",
    )
    activities[4]["summary"] = (
        f"Estimated {budget_ctx['currency']} {budget_ctx['estimated_total_cost']:,.0f} vs "
        f"budget {budget_ctx['currency']} {budget_ctx['total_budget']:,.0f}."
    )
    _emit(on_event, {"type": "agent_update", "agent": dict(activities[4]), "agents": [dict(a) for a in activities]})

    # 6. Itinerary Generation Agent
    itinerary_ctx = _run_step(
        5,
        lambda: run_itinerary_generation_agent(planner_ctx, research_ctx, weather_ctx, transport_ctx, budget_ctx),
        lambda r: r.get("llm_provider", "deterministic"),
    )
    activities[5]["summary"] = f"Generated {len(itinerary_ctx['itinerary'])}-day itinerary ({itinerary_ctx['llm_provider']})."
    _emit(on_event, {"type": "agent_update", "agent": dict(activities[5]), "agents": [dict(a) for a in activities]})

    # 7. Travel Validation Agent
    validation_ctx = _run_step(
        6,
        lambda: run_travel_validation_agent(
            planner_ctx, research_ctx, weather_ctx, transport_ctx, budget_ctx, itinerary_ctx
        ),
        lambda r: f"confidence:{r['confidence_score']}%",
    )
    activities[6]["summary"] = (
        f"Validation {'passed' if validation_ctx['is_valid'] else 'flagged issues'} "
        f"(Confidence: {validation_ctx['confidence_score']}%)."
    )
    _emit(on_event, {"type": "agent_update", "agent": dict(activities[6]), "agents": [dict(a) for a in activities]})

    llm_provider = itinerary_ctx.get("llm_provider") or research_ctx.get("llm_provider") or "deterministic"

    plan = TravelPlanResponse(
        trip_title=itinerary_ctx["trip_title"],
        duration_days=planner_ctx["duration_days"],
        preferences=preferences,
        missing_information=planner_ctx["missing_information"],
        destination_summary=research_ctx["destination_summary"],
        attractions=research_ctx["attractions"],
        weather=weather_ctx,
        transportation=transport_ctx,
        budget=budget_ctx,
        itinerary=itinerary_ctx["itinerary"],
        validation=validation_ctx,
        travel_tips=itinerary_ctx["travel_tips"],
        agent_activity=activities,
        llm_provider_used=llm_provider,
        created_at=datetime.now(timezone.utc),
    )
    _emit(on_event, {"type": "complete", "plan": plan.model_dump(mode="json")})
    return plan
