"""Agent 5: Budget Optimization Agent — calculates itemized costs, detects overruns, and suggests savings."""

from typing import Any, Dict, List


def run_budget_optimization_agent(
    planner_ctx: Dict[str, Any],
    transport_ctx: Dict[str, Any],
    research_ctx: Dict[str, Any],
) -> Dict[str, Any]:
    """Estimate categorized travel expenses and evaluate against user's total budget."""
    currency = planner_ctx.get("currency", "USD")
    total_budget = float(planner_ctx["total_budget"])
    travelers = int(planner_ctx["travelers"])
    days = int(planner_ctx["duration_days"])
    nights = max(days - 1, 1)
    style = (planner_ctx.get("travel_style") or "Balanced").lower()

    mult = {"INR": 84.0, "EUR": 0.92, "GBP": 0.79, "USD": 1.0}.get(currency, 1.0)
    rooms = max(1, (travelers + 1) // 2)

    # Style-based daily baseline rates (in USD before currency scaling)
    if "budget" in style or "backpack" in style:
        nightly_room_usd, daily_food_pp_usd, daily_act_pp_usd, local_transit_pp_usd = 45.0, 22.0, 15.0, 8.0
    elif "luxury" in style or "premium" in style:
        nightly_room_usd, daily_food_pp_usd, daily_act_pp_usd, local_transit_pp_usd = 210.0, 85.0, 65.0, 30.0
    else:
        nightly_room_usd, daily_food_pp_usd, daily_act_pp_usd, local_transit_pp_usd = 105.0, 42.0, 30.0, 15.0

    # Pick recommended transport option cost (or 0 if inter-city skipped)
    transport_cost = 0.0
    transport_note = "Local transit only (inter-city transport skipped)."
    options = transport_ctx.get("options") or []
    if options:
        rec = next((o for o in options if o.get("is_recommended")), options[0])
        transport_cost = float(rec.get("estimated_cost_total") or 0.0)
        transport_note = f"Based on recommended {rec['mode']} estimate ({rec['estimated_duration']})."

    accommodation_cost = round(nightly_room_usd * rooms * nights * mult, 2)
    food_cost = round(daily_food_pp_usd * travelers * days * mult, 2)

    # Factor in any entry fees discovered by Destination Research Agent + activity baseline
    attractions = research_ctx.get("attractions") or []
    known_entry = sum(float(a.get("estimated_entry_cost") or 0.0) for a in attractions[:days * 2]) * travelers
    activities_cost = round(max(daily_act_pp_usd * travelers * days * mult, known_entry), 2)

    misc_cost = round((local_transit_pp_usd * travelers * days * mult) + 0.06 * (accommodation_cost + food_cost), 2)

    raw_categories = [
        ("Accommodation", accommodation_cost, f"{rooms} room(s) x {nights} night(s) ({style.title()} tier estimate)."),
        ("Transportation", round(transport_cost, 2), transport_note),
        ("Food & Dining", food_cost, f"Meals & cafes for {travelers} traveler(s) over {days} day(s)."),
        ("Activities & Sightseeing", activities_cost, "Entry tickets, tours, and local experiences."),
        ("Local Transit & Miscellaneous", misc_cost, "Metro/cabs, SIM/connectivity, and contingency buffer."),
    ]

    estimated_total = round(sum(amt for _, amt, _ in raw_categories), 2)
    remaining = round(total_budget - estimated_total, 2)
    exceeds = estimated_total > total_budget

    categories: List[Dict[str, Any]] = []
    for name, amt, note in raw_categories:
        share = round((amt / estimated_total) * 100.0, 1) if estimated_total > 0 else 0.0
        categories.append(
            {
                "category": name,
                "estimated_amount": amt,
                "share_pct": share,
                "notes": note,
            }
        )

    alternatives: List[str] = []
    if exceeds:
        deficit = round(estimated_total - total_budget, 2)
        alternatives.append(
            f"Estimated cost exceeds your budget by {currency} {deficit:,.2f}. Consider shifting accommodation "
            "from central hotels to boutique guesthouses/homestays to reduce lodging spend by 25–35%."
        )
        if options and len(options) > 1:
            cheapest = min(options, key=lambda o: o["estimated_cost_total"])
            if cheapest["estimated_cost_total"] < transport_cost:
                savings = round(transport_cost - cheapest["estimated_cost_total"], 2)
                alternatives.append(
                    f"Switch inter-city travel to {cheapest['mode']} to save ~{currency} {savings:,.2f}."
                )
        alternatives.append(
            "Balance paid attractions with free public landmarks, walking neighborhoods, and local street/market dining."
        )
    else:
        alternatives.append(
            f"Estimated plan stays within budget with ~{currency} {remaining:,.2f} buffer for shopping or upgrades."
        )
        alternatives.append(
            "Book inter-city transit early and bundle attraction passes to preserve your contingency margin."
        )

    return {
        "currency": currency,
        "total_budget": total_budget,
        "estimated_total_cost": estimated_total,
        "remaining_or_deficit": remaining,
        "exceeds_budget": exceeds,
        "cost_per_person": round(estimated_total / max(travelers, 1), 2),
        "categories": categories,
        "cost_saving_alternatives": alternatives,
    }
