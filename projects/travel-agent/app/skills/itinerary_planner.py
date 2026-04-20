import json
from pathlib import Path

from app.config import DATA_DIR
from app.schemas.itinerary import Itinerary, ItineraryDay
from app.schemas.request import TravelRequest


def build_itinerary(destination: str, request: TravelRequest) -> Itinerary:
    poi_path = Path(DATA_DIR) / f"poi_{destination.lower()}.json"
    payload = json.loads(poi_path.read_text())
    days = [ItineraryDay(**item) for item in payload["days"][: request.min_days + 1]]
    return Itinerary(
        destination=destination,
        days=days,
        rail_booking_advice=payload.get("rail_booking_advice", []),
        local_transport_advice=payload.get("local_transport_advice", []),
    )
