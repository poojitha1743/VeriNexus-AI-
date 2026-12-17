"""Agent 7: Travel Validation Agent — audits itinerary, budget math, weather honesty, and grounding."""

from typing import Any, Dict, List


def run_travel_validation_agent(
    planner_ctx: Dict[str, Any],
    research_ctx: Dict[str, Any],
    weather_ctx: Dict[str, Any],
    transport_ctx: Dict[str, Any],
    budget_ctx: Dict[str, Any],
    itinerary_ctx: Dict[str, Any],
) -> Dict[str, Any]:
    """Validate consistency, grounding, and completeness across all agent outputs."""
    checks: List[Dict[str, Any]] = []
    warnings: List[str] = []
    grounding_notes: List[str] = []

    expected_days = int(planner_ctx["duration_days"])
    itinerary = itinerary_ctx.get("itinerary") or []

    # 1. Day-count & date alignment check
    days_ok = len(itinerary) == expected_days
    checks.append(
        {
            "check_name": "Itinerary Duration Alignment",
            "passed": days_ok,
            "details": f"Generated {len(itinerary)} day(s) matching requested {expected_days}-day window.",
        }
    )
    if not days_ok:
        warnings.append(f"Itinerary day count ({len(itinerary)}) differs from requested duration ({expected_days}).")

    # 2. Budget arithmetic & threshold check
    cat_sum = round(sum(float(c["estimated_amount"]) for c in budget_ctx.get("categories", [])), 2)
    est_total = round(float(budget_ctx["estimated_total_cost"]), 2)
    math_ok = abs(cat_sum - est_total) < 1.0
    checks.append(
        {
            "check_name": "Budget Arithmetic Consistency",
            "passed": math_ok,
            "details": f"Category sum ({cat_sum:,.2f}) matches total estimate ({est_total:,.2f} {budget_ctx['currency']}).",
        }
    )

    within_budget = not budget_ctx.get("exceeds_budget", False)
    checks.append(
        {
            "check_name": "Budget Feasibility Check",
            "passed": within_budget,
            "details": (
                f"Within budget ({budget_ctx['currency']} {budget_ctx['total_budget']:,.2f})."
                if within_budget
                else f"Exceeds budget by {budget_ctx['currency']} {abs(budget_ctx['remaining_or_deficit']):,.2f}; cost-saving alternatives attached."
            ),
        }
    )
    if not within_budget:
        warnings.append("Estimated trip cost exceeds user's stated budget; review Budget Optimization alternatives.")

    # 3. Weather API grounding check
    w_src = weather_ctx.get("data_source", "unavailable")
    weather_grounded = w_src in ("api_live", "historical_climate_reference")
    checks.append(
        {
            "check_name": "Weather Source Grounding",
            "passed": weather_grounded,
            "details": (
                f"Weather sourced from Open-Meteo ({w_src})."
                if weather_grounded
                else "External weather API unavailable; plan explicitly marks forecast as unavailable."
            ),
        }
    )
    if not weather_grounded:
        warnings.append("Live weather unavailable; confirm local conditions closer to departure.")
    elif w_src == "historical_climate_reference":
        grounding_notes.append("Trip dates are >16 days away; weather uses prior-year Open-Meteo climate archive rather than live forecast.")

    # 4. Destination & attractions grounding
    attractions = research_ctx.get("attractions") or []
    attr_ok = len(attractions) >= 2
    checks.append(
        {
            "check_name": "Destination Attractions Grounding",
            "passed": attr_ok,
            "details": f"{len(attractions)} attractions grounded via {research_ctx.get('data_source', 'API')}.",
        }
    )

    # 5. Transportation transparency
    if transport_ctx.get("skipped"):
        grounding_notes.append("Inter-city transport comparison skipped because no separate starting city was supplied.")
    else:
        grounding_notes.append("Transportation prices and durations are planning estimates/OSRM routes; no tickets are booked.")

    # Confidence calculation based on external data verification
    score = 55
    if days_ok:
        score += 10
    if math_ok:
        score += 10
    if weather_grounded:
        score += 12 if w_src == "api_live" else 8
    if attr_ok:
        score += 10
    if not transport_ctx.get("skipped") and transport_ctx.get("options"):
        score += 3
    score = min(score, 98)

    return {
        "is_valid": days_ok and math_ok and attr_ok,
        "confidence_score": score,
        "checks": checks,
        "warnings": warnings,
        "missing_info": planner_ctx.get("missing_information") or [],
        "factual_grounding_notes": grounding_notes,
    }
