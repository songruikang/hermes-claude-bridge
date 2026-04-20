from app.orchestrator import run_travel_agent_for_context
from app.personalization.profile_resolver import build_planning_context
from app.schemas.intent import TripPlanningIntent
from app.schemas.profile import UserTravelProfile


def test_orchestrator_accepts_travel_planning_context():
    profile = UserTravelProfile(
        home_airport="LON",
        default_budget_eur=250,
        allow_monday_leave_default=True,
        red_eye_tolerance="low",
        pace_preference="medium",
        travel_style_tags=["food", "city_walk"],
        hard_dislikes=["overnight_flight"],
        return_strategy_bias="sunday_night",
    )
    intent = TripPlanningIntent(target_window="next_30_days")
    context = build_planning_context(intent=intent, user_profile=profile, source="web_ui")

    result = run_travel_agent_for_context(context)

    assert result.summary
    assert result.top_candidates
    assert result.resolved_request.origin == "LON"
    assert result.user_profile_snapshot.home_airport == "LON"
    assert result.runtime_context.source == "web_ui"
