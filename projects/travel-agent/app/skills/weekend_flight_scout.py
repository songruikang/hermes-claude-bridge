import json
from pathlib import Path

from app.config import DATA_DIR
from app.schemas.flight_option import FlightOption
from app.schemas.request import TravelRequest


def scout_weekend_flights(request: TravelRequest) -> list[FlightOption]:
    data_path = Path(DATA_DIR) / "flights.json"
    records = json.loads(data_path.read_text())
    flights = [FlightOption(**item) for item in records]
    return [f for f in flights if f.price_eur <= request.max_budget_eur + 40]
