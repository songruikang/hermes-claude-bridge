from app.schemas.flight_option import FlightOption
from app.schemas.request import TravelRequest
from app.skills.trip_candidate_ranker import rank_trip_candidates


def test_ranker_keeps_only_best_option_per_destination():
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
            destination="Barcelona",
            depart_at="2026-05-08T20:10:00",
            return_at="2026-05-10T22:10:00",
            price_eur=160,
            airline="Mock Air",
            flight_duration_hours=2.1,
            return_strategy="sunday_night",
            is_red_eye=False,
        ),
    ]

    ranked = rank_trip_candidates(flights, request)

    assert [item.destination for item in ranked] == ["Paris", "Barcelona"]
