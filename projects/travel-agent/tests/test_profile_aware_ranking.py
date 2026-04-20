from app.schemas.flight_option import FlightOption
from app.schemas.profile import UserTravelProfile
from app.schemas.request import TravelRequest
from app.skills.trip_candidate_ranker import rank_trip_candidates


def test_ranker_prefers_walkable_city_when_profile_dislikes_far_airport_and_tight_transfers():
    request = TravelRequest(
        origin="LON",
        max_budget_eur=250,
        min_days=2,
        max_days=4,
        allow_monday_leave=True,
        red_eye_tolerance="low",
        pace_preference="medium",
    )
    flights = [
        FlightOption(
            destination="Paris",
            depart_at="2026-05-08T19:40:00",
            return_at="2026-05-10T21:10:00",
            price_eur=120,
            airline="Mock Air",
            flight_duration_hours=1.3,
            return_strategy="sunday_night",
            is_red_eye=False,
        ),
        FlightOption(
            destination="Rome",
            depart_at="2026-05-09T07:20:00",
            return_at="2026-05-10T22:00:00",
            price_eur=110,
            airline="Mock Air",
            flight_duration_hours=1.7,
            return_strategy="sunday_night",
            is_red_eye=False,
        ),
    ]
    profile = UserTravelProfile(
        home_airport="LON",
        default_budget_eur=250,
        allow_monday_leave_default=True,
        red_eye_tolerance="low",
        pace_preference="medium",
        travel_style_tags=["city_walk"],
        hard_dislikes=["airport_far_from_city", "too_many_transfers"],
        return_strategy_bias="sunday_night",
    )

    ranked = rank_trip_candidates(flights, request, profile=profile)

    assert ranked[0].destination == "Paris"
    assert any("步行" in text or "通勤" in text for text in ranked[0].explanations)


def test_ranker_prefers_sunday_night_when_profile_has_return_strategy_bias():
    request = TravelRequest(
        origin="LON",
        max_budget_eur=250,
        min_days=2,
        max_days=4,
        allow_monday_leave=True,
        red_eye_tolerance="low",
        pace_preference="medium",
    )
    flights = [
        FlightOption(
            destination="Paris",
            depart_at="2026-05-08T19:40:00",
            return_at="2026-05-11T06:50:00",
            price_eur=105,
            airline="Mock Air",
            flight_duration_hours=1.3,
            return_strategy="monday_early",
            is_red_eye=False,
        ),
        FlightOption(
            destination="Amsterdam",
            depart_at="2026-05-08T18:15:00",
            return_at="2026-05-10T20:50:00",
            price_eur=140,
            airline="Mock Air",
            flight_duration_hours=1.2,
            return_strategy="sunday_night",
            is_red_eye=False,
        ),
    ]
    profile = UserTravelProfile(
        home_airport="LON",
        default_budget_eur=250,
        allow_monday_leave_default=True,
        red_eye_tolerance="low",
        pace_preference="medium",
        travel_style_tags=[],
        hard_dislikes=[],
        return_strategy_bias="sunday_night",
    )

    ranked = rank_trip_candidates(flights, request, profile=profile)

    assert ranked[0].destination == "Amsterdam"
    assert any("返程偏好" in text or "周日晚返程" in text for text in ranked[0].explanations)
