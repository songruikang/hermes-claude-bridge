from pydantic import BaseModel

from app.schemas.itinerary import Itinerary
from app.schemas.planning_context import RuntimeContext
from app.schemas.profile import UserTravelProfile
from app.schemas.request import TravelRequest
from app.schemas.tradeoff import ReturnTradeoff
from app.schemas.trip_candidate import TripCandidate


class ResultBundle(BaseModel):
    summary: str
    top_candidates: list[TripCandidate]
    selected_tradeoff: ReturnTradeoff
    selected_itinerary: Itinerary
    assumptions: list[str]
    resolved_request: TravelRequest | None = None
    user_profile_snapshot: UserTravelProfile | None = None
    runtime_context: RuntimeContext | None = None
