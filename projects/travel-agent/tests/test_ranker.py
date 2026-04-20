from app.schemas.flight_option import FlightOption
from app.schemas.request import TravelRequest
from app.skills.trip_candidate_ranker import rank_trip_candidates


def test_ranker_sorts_candidates_by_score():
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
            destination="Rome",
            depart_at="2026-05-09T07:20:00",
            return_at="2026-05-10T22:00:00",
            price_eur=210,
            airline="Mock Air",
            flight_duration_hours=2.4,
            return_strategy="sunday_night",
            is_red_eye=False,
        ),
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
    ]

    ranked = rank_trip_candidates(flights, request)

    assert ranked[0].destination == "Paris"
    assert ranked[0].score > ranked[1].score
    assert ranked[0].explanations
