from app.schemas.flight_option import FlightOption
from app.schemas.profile import UserTravelProfile
from app.schemas.request import TravelRequest


DESTINATION_BASE_SCORE = {
    "Paris": 28,
    "Barcelona": 25,
    "Rome": 22,
    "Amsterdam": 24,
}

DESTINATION_TRAITS = {
    "Paris": {"walkable_city", "dense_poi", "airport_ok"},
    "Barcelona": {"walkable_city", "dense_poi", "airport_ok"},
    "Amsterdam": {"walkable_city", "dense_poi", "airport_ok"},
    "Rome": {"dense_poi", "airport_far_from_city"},
}


def score_flight_option(
    flight: FlightOption,
    request: TravelRequest,
    profile: UserTravelProfile | None = None,
) -> tuple[int, int, int, int, int, list[str]]:
    cost_score = max(0, 30 - max(0, flight.price_eur - 100) // 8)
    time_score = max(8, 25 - int((flight.flight_duration_hours - 1.0) * 5))

    fatigue_penalty = 6 if flight.is_red_eye and request.red_eye_tolerance == "low" else 0
    monday_penalty = 3 if (flight.return_strategy == "monday_late" and not request.allow_monday_leave) else 0
    fatigue_score = max(6, 20 - fatigue_penalty - monday_penalty)

    weekend_playability_score = DESTINATION_BASE_SCORE.get(flight.destination, 20)
    explanations = []
    traits = DESTINATION_TRAITS.get(flight.destination, set())

    if profile:
        if "city_walk" in profile.travel_style_tags and "walkable_city" in traits:
            weekend_playability_score += 4
            explanations.append("符合你的步行漫游偏好，城市内通勤更轻松")
        if "airport_far_from_city" in profile.hard_dislikes and "airport_far_from_city" in traits:
            weekend_playability_score -= 5
            explanations.append("机场到市区通勤偏长，不完全符合你的偏好")
        if profile.return_strategy_bias == flight.return_strategy:
            fatigue_score += 7
            weekend_playability_score += 2
            explanations.append("符合你的返程偏好，整体节奏更稳")

    score = cost_score + time_score + fatigue_score + weekend_playability_score

    if flight.price_eur <= request.max_budget_eur:
        explanations.append("总花费在预算内")
    if flight.return_strategy == "sunday_night":
        explanations.append("周日晚返程，不额外占用工作日")
    elif flight.return_strategy.startswith("monday") and request.allow_monday_leave:
        explanations.append("可接受周一返程，换取更多在地时间")
    if flight.flight_duration_hours <= 1.5:
        explanations.append("飞行时间短，适合周末短途")
    if flight.destination in {"Paris", "Barcelona", "Amsterdam"}:
        explanations.append("城市景点密度高，短周末可玩性强")

    return score, cost_score, time_score, fatigue_score, weekend_playability_score, explanations
