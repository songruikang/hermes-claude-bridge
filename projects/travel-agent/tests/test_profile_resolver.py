from app.personalization.profile_resolver import build_planning_context, resolve_request_from_context
from app.schemas.intent import TripPlanningIntent
from app.schemas.profile import UserTravelProfile


def test_resolve_request_from_context_applies_profile_defaults_and_intent_overrides():
    profile = UserTravelProfile(
        home_airport="BER",
        default_budget_eur=180,
        allow_monday_leave_default=False,
        red_eye_tolerance="low",
        pace_preference="light",
        travel_style_tags=["city_walk"],
        hard_dislikes=["overnight_flight"],
        return_strategy_bias="sunday_night",
    )
    intent = TripPlanningIntent(
        target_window="next_30_days",
        override_budget_eur=220,
        must_not_take_leave=True,
        wants_relaxing_trip=True,
        special_context="最近比较累",
    )

    context = build_planning_context(intent=intent, user_profile=profile, source="hermes_chat")
    request = resolve_request_from_context(context)

    assert request.origin == "BER"
    assert request.max_budget_eur == 220
    assert request.allow_monday_leave is False
    assert request.pace_preference == "light"
    assert request.red_eye_tolerance == "low"
    assert context.runtime_context.source == "hermes_chat"
