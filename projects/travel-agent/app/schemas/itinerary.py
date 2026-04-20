from pydantic import BaseModel


class ItineraryDay(BaseModel):
    day: int
    base_area: str
    activities: list[str]
    transport: str
    notes: str


class Itinerary(BaseModel):
    destination: str
    days: list[ItineraryDay]
    rail_booking_advice: list[str]
    local_transport_advice: list[str]
