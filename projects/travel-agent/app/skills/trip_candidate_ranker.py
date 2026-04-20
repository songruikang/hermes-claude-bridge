from app.logic.scoring import score_flight_option
from app.schemas.flight_option import FlightOption
from app.schemas.profile import UserTravelProfile
from app.schemas.request import TravelRequest
from app.schemas.trip_candidate import TripCandidate


def rank_trip_candidates(
    flights: list[FlightOption],
    request: TravelRequest,
    profile: UserTravelProfile | None = None,
) -> list[TripCandidate]:
    best_by_destination: dict[str, TripCandidate] = {}
    for flight in flights:
        score, cost_score, time_score, fatigue_score, weekend_playability_score, explanations = score_flight_option(
            flight,
            request,
            profile=profile,
        )
        candidate = TripCandidate(
            destination=flight.destination,
            score=score,
            cost_score=cost_score,
            time_score=time_score,
            fatigue_score=fatigue_score,
            weekend_playability_score=weekend_playability_score,
            explanations=explanations,
        )
        existing = best_by_destination.get(flight.destination)
        if existing is None or candidate.score > existing.score:
            best_by_destination[flight.destination] = candidate
    return sorted(best_by_destination.values(), key=lambda item: item.score, reverse=True)
