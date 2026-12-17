"""End-to-end tests for VeriNexus Multi-Agent Travel Planning System, MongoDB, and APIs."""

from datetime import date, timedelta
from unittest.mock import patch

from backend.agents.budget_optimization_agent import run_budget_optimization_agent
from backend.agents.destination_research_agent import run_destination_research_agent
from backend.agents.itinerary_generation_agent import run_itinerary_generation_agent
from backend.agents.orchestrator import run_travel_orchestrator
from backend.agents.travel_planner_agent import run_travel_planner_agent
from backend.agents.travel_validation_agent import run_travel_validation_agent
from backend.agents.transportation_agent import run_transportation_agent
from backend.agents.weather_intelligence_agent import run_weather_intelligence_agent
from backend.models.schemas import TravelPreferencesRequest


def _sample_prefs(with_origin: bool = True) -> TravelPreferencesRequest:
    dep = date.today() + timedelta(days=3)
    ret = dep + timedelta(days=2)
    return TravelPreferencesRequest(
        starting_location="Mumbai" if with_origin else "",
        destination="Jaipur",
        departure_date=dep,
        return_date=ret,
        travelers=2,
        total_budget=850,
        currency="USD",
        travel_style="Balanced",
        interests=["Historical Places", "Food"],
        preferred_transportation="Any",
    )


def test_health_and_mongodb_connection(api_client):
    resp = api_client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["mongodb"]["connected"] is True


def test_invalid_dates_and_missing_destination(api_client):
    dep = date.today() + timedelta(days=5)
    bad_dates = api_client.post(
        "/api/travel/plan",
        json={
            "destination": "Jaipur",
            "departure_date": str(dep),
            "return_date": str(dep - timedelta(days=2)),
            "travelers": 2,
            "total_budget": 500,
        },
    )
    assert bad_dates.status_code == 422

    too_long = api_client.post(
        "/api/travel/plan",
        json={
            "destination": "Jaipur",
            "departure_date": str(dep),
            "return_date": str(dep + timedelta(days=30)),
            "travelers": 2,
            "total_budget": 500,
        },
    )
    assert too_long.status_code == 422


def test_agents_individually_and_orchestrator_skipping(test_db):
    prefs_no_origin = _sample_prefs(with_origin=False)
    planner = run_travel_planner_agent(prefs_no_origin)
    assert planner["duration_days"] == 3
    assert planner["workflow_flags"]["run_transportation"] is False
    assert len(planner["missing_information"]) >= 1

    # Mock external calls to keep unit test fast & deterministic
    with (
        patch("backend.agents.destination_research_agent.geocode_location", return_value={"name": "Jaipur", "country": "India", "latitude": 26.9124, "longitude": 75.7873}),
        patch("backend.agents.destination_research_agent.fetch_destination_overview", return_value="Jaipur is the capital of Rajasthan."),
        patch("backend.agents.destination_research_agent.fetch_nearby_attractions_wiki", return_value=[
            {"name": "Hawa Mahal", "distance_m": 500, "url": "https://en.wikipedia.org/wiki/Hawa_Mahal", "source": "wikipedia_geosearch"},
            {"name": "Amber Fort", "distance_m": 8000, "url": "https://en.wikipedia.org/wiki/Amber_Fort", "source": "wikipedia_geosearch"},
        ]),
        patch("backend.agents.destination_research_agent.fetch_destination_web_highlights", return_value=[]),
        patch("backend.agents.destination_research_agent.generate_structured_json", return_value=(None, "deterministic")),
        patch("backend.agents.weather_intelligence_agent.fetch_weather_for_dates", return_value={
            "data_source": "api_live",
            "location_resolved": "Jaipur, India",
            "summary": "Live forecast",
            "daily_forecast": [{"date": planner["departure_date"], "condition": "Clear sky", "temp_min_c": 18.0, "temp_max_c": 29.0, "precipitation_mm": 0.0, "wind_kmh": 10.0, "advisory": None}],
        }),
        patch("backend.agents.itinerary_generation_agent.generate_structured_json", return_value=(None, "deterministic")),
    ):
        research = run_destination_research_agent(planner)
        assert len(research["attractions"]) >= 2

        weather = run_weather_intelligence_agent(planner, geo=research["geo"])
        assert weather["data_source"] == "api_live"

        transport = run_transportation_agent(planner, dest_geo=research["geo"])
        assert transport["skipped"] is True

        budget = run_budget_optimization_agent(planner, transport, research)
        assert budget["estimated_total_cost"] > 0

        itinerary = run_itinerary_generation_agent(planner, research, weather, transport, budget)
        assert len(itinerary["itinerary"]) == 3

        validation = run_travel_validation_agent(planner, research, weather, transport, budget, itinerary)
        assert validation["is_valid"] is True
        assert validation["confidence_score"] >= 80


def test_unavailable_external_weather_api_handled_honestly(test_db):
    prefs = _sample_prefs(with_origin=True)
    with (
        patch("backend.agents.destination_research_agent.geocode_location", return_value=None),
        patch("backend.agents.destination_research_agent.fetch_destination_overview", return_value=None),
        patch("backend.agents.destination_research_agent.fetch_destination_web_highlights", return_value=[]),
        patch("backend.agents.destination_research_agent.generate_structured_json", return_value=(None, "deterministic")),
        patch("backend.agents.weather_intelligence_agent.fetch_weather_for_dates", return_value={
            "data_source": "unavailable",
            "location_resolved": "Jaipur",
            "summary": "Weather API unreachable.",
            "daily_forecast": [],
        }),
        patch("backend.agents.transportation_agent.evaluate_transport_options", return_value={
            "origin": "Mumbai",
            "destination": "Jaipur",
            "distance_km": 920.0,
            "skipped": False,
            "summary": "Computed options",
            "options": [
                {"mode": "Flight", "provider_or_route": "BOM-JAI", "estimated_duration": "3h 15m", "estimated_cost_total": 320.0, "currency": "USD", "data_source": "computed_estimate", "is_recommended": True, "notes": "Estimate"}
            ],
        }),
        patch("backend.agents.itinerary_generation_agent.generate_structured_json", return_value=(None, "deterministic")),
    ):
        plan = run_travel_orchestrator(prefs)
        assert plan.weather.data_source == "unavailable"
        assert any("unavailable" in w.lower() for w in plan.validation.warnings)


def test_auth_save_retrieve_and_stream_workflow(api_client):
    # 1. Register & Login
    reg = api_client.post(
        "/api/auth/register",
        json={"name": "Travel Tester", "email": "tester@verinexus.example.com", "password": "secret123"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Unauthenticated access to saved plans must fail
    assert api_client.get("/api/travel/plans").status_code == 401

    # 2. Generate plan via SSE streaming endpoint (with mocked fast external calls)
    prefs_payload = _sample_prefs(with_origin=True).model_dump(mode="json")
    with (
        patch("backend.agents.destination_research_agent.geocode_location", return_value={"name": "Jaipur", "country": "India", "latitude": 26.9124, "longitude": 75.7873}),
        patch("backend.agents.destination_research_agent.fetch_destination_overview", return_value="Jaipur overview."),
        patch("backend.agents.destination_research_agent.fetch_nearby_attractions_wiki", return_value=[
            {"name": "City Palace", "distance_m": 200, "url": "https://en.wikipedia.org/wiki/City_Palace,_Jaipur", "source": "wikipedia_geosearch"},
            {"name": "Jantar Mantar", "distance_m": 300, "url": "https://en.wikipedia.org/wiki/Jantar_Mantar,_Jaipur", "source": "wikipedia_geosearch"},
        ]),
        patch("backend.agents.destination_research_agent.fetch_destination_web_highlights", return_value=[]),
        patch("backend.agents.destination_research_agent.generate_structured_json", return_value=(None, "deterministic")),
        patch("backend.agents.weather_intelligence_agent.fetch_weather_for_dates", return_value={
            "data_source": "api_live",
            "location_resolved": "Jaipur, India",
            "summary": "Live Open-Meteo",
            "daily_forecast": [],
        }),
        patch("backend.agents.transportation_agent.evaluate_transport_options", return_value={
            "origin": "Mumbai",
            "destination": "Jaipur",
            "distance_km": 920.0,
            "skipped": False,
            "summary": "Flight & Train options",
            "options": [
                {"mode": "Flight", "provider_or_route": "BOM-JAI", "estimated_duration": "3h", "estimated_cost_total": 320.0, "currency": "USD", "data_source": "computed_estimate", "is_recommended": True, "notes": "Estimate"}
            ],
        }),
        patch("backend.agents.itinerary_generation_agent.generate_structured_json", return_value=(None, "deterministic")),
    ):
        stream_resp = api_client.post("/api/travel/plan/stream", json=prefs_payload, headers=headers)
        assert stream_resp.status_code == 200
        assert '"type": "complete"' in stream_resp.text

        plan_resp = api_client.post("/api/travel/plan", json=prefs_payload, headers=headers)
        assert plan_resp.status_code == 200
        plan_json = plan_resp.json()

    # 3. Save plan to MongoDB & retrieve
    save_resp = api_client.post("/api/travel/plans", json={"plan": plan_json}, headers=headers)
    assert save_resp.status_code == 201
    saved_id = save_resp.json()["plan_id"]

    list_resp = api_client.get("/api/travel/plans", headers=headers)
    assert list_resp.status_code == 200
    assert any(p["plan_id"] == saved_id for p in list_resp.json())

    get_resp = api_client.get(f"/api/travel/plans/{saved_id}", headers=headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["plan_id"] == saved_id

    hist_resp = api_client.get("/api/travel/history", headers=headers)
    assert hist_resp.status_code == 200
    assert len(hist_resp.json()) >= 1

    del_resp = api_client.delete(f"/api/travel/plans/{saved_id}", headers=headers)
    assert del_resp.status_code == 200
    assert api_client.get(f"/api/travel/plans/{saved_id}", headers=headers).status_code == 404
