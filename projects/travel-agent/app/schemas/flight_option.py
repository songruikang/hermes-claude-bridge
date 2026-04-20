from pydantic import BaseModel


class FlightOption(BaseModel):
    destination: str
    depart_at: str
    return_at: str
    price_eur: int
    airline: str
    flight_duration_hours: float
    return_strategy: str
    is_red_eye: bool = False
