from app.schemas.flight_option import FlightOption
from app.schemas.request import TravelRequest
from app.schemas.tradeoff import ReturnTradeoff, TradeoffOption


SUMMARY_BY_STRATEGY = {
    "sunday_night": "最均衡，不影响工作日",
    "monday_early": "多半天可玩时间，但周一更累",
    "monday_late": "在地时间最多，但需要明显请假成本",
}


USABLE_HOURS = {
    "sunday_night": 34,
    "monday_early": 40,
    "monday_late": 46,
}


def analyze_return_tradeoffs(destination: str, flights: list[FlightOption], request: TravelRequest) -> ReturnTradeoff:
    matching = [f for f in flights if f.destination == destination]
    baseline_price = min(f.price_eur for f in matching)
    options = []
    for flight in sorted(matching, key=lambda x: x.return_strategy):
        leave_cost = 0.0
        if flight.return_strategy == "monday_early":
            leave_cost = 0.5
        elif flight.return_strategy == "monday_late":
            leave_cost = 1.0
        fatigue_cost = 2 if flight.return_strategy == "sunday_night" else 6 if flight.return_strategy == "monday_early" else 4
        if flight.is_red_eye:
            fatigue_cost += 2
        if not request.allow_monday_leave and flight.return_strategy != "sunday_night":
            leave_cost += 1.0
        options.append(
            TradeoffOption(
                strategy=flight.return_strategy,
                price_delta=flight.price_eur - baseline_price,
                leave_cost=leave_cost,
                fatigue_cost=fatigue_cost,
                usable_time_hours=USABLE_HOURS.get(flight.return_strategy, 32),
                summary=SUMMARY_BY_STRATEGY.get(flight.return_strategy, "一般"),
            )
        )
    return ReturnTradeoff(destination=destination, options=options)
