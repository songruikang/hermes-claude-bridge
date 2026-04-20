from app.schemas.intent import TripPlanningIntent
from app.schemas.planning_context import RuntimeContext, TravelPlanningContext
from app.schemas.profile import UserTravelProfile
from app.schemas.request import TravelRequest


def build_planning_context(
    intent: TripPlanningIntent,
    user_profile: UserTravelProfile,
    source: str = "web_ui",
    current_month: str | None = None,
    calendar_free_weekends: list[str] | None = None,
) -> TravelPlanningContext:
    return TravelPlanningContext(
        intent=intent,
        user_profile=user_profile,
        runtime_context=RuntimeContext(
            source=source,
            current_month=current_month,
            calendar_free_weekends=calendar_free_weekends or [],
        ),
    )


def resolve_request_from_context(context: TravelPlanningContext) -> TravelRequest:
    budget = context.intent.override_budget_eur or context.user_profile.default_budget_eur
    allow_monday_leave = context.user_profile.allow_monday_leave_default and not context.intent.must_not_take_leave
    pace_preference = "light" if context.intent.wants_relaxing_trip else context.user_profile.pace_preference

    return TravelRequest(
        origin=context.user_profile.home_airport,
        max_budget_eur=budget,
        min_days=2,
        max_days=4,
        allow_monday_leave=allow_monday_leave,
        red_eye_tolerance=context.user_profile.red_eye_tolerance,
        pace_preference=pace_preference,
    )


def build_profile_from_request(request: TravelRequest) -> UserTravelProfile:
    return UserTravelProfile(
        home_airport=request.origin,
        default_budget_eur=request.max_budget_eur,
        allow_monday_leave_default=request.allow_monday_leave,
        red_eye_tolerance=request.red_eye_tolerance,
        pace_preference=request.pace_preference,
        travel_style_tags=[],
        hard_dislikes=[],
        return_strategy_bias="sunday_night",
    )
