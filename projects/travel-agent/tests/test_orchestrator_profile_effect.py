from app.orchestrator import run_travel_agent_for_context
from app.personalization.profile_resolver import build_planning_context
from app.schemas.intent import TripPlanningIntent
from app.schemas.profile import UserTravelProfile


def test_orchestrator_uses_profile_to_shape_candidate_explanations():
    profile = UserTravelProfile(
        home_airport="LON",
        default_budget_eur=250,
        allow_monday_leave_default=True,
        red_eye_tolerance="low",
        pace_preference="medium",
        travel_style_tags=["city_walk"],
        hard_dislikes=["airport_far_from_city"],
        return_strategy_bias="sunday_night",
    )
    context = build_planning_context(
        intent=TripPlanningIntent(target_window="next_30_days"),
        user_profile=profile,
        source="hermes_chat",
    )

    result = run_travel_agent_for_context(context)

    assert result.user_profile_snapshot is not None
    assert any(
        "步行" in text or "返程偏好" in text or "通勤" in text
        for text in result.top_candidates[0].explanations
    )
