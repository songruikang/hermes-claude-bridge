from app.orchestrator import run_travel_agent
from app.schemas.request import TravelRequest


def test_orchestrator_returns_result_bundle():
    request = TravelRequest(
        origin="LON",
        max_budget_eur=250,
        min_days=2,
        max_days=4,
        allow_monday_leave=True,
        red_eye_tolerance="low",
        pace_preference="medium",
    )

    result = run_travel_agent(request)

    assert result.summary
    assert len(result.top_candidates) >= 1
    assert result.selected_tradeoff.destination == result.top_candidates[0].destination
    assert result.selected_itinerary.destination == result.top_candidates[0].destination
    assert result.assumptions
