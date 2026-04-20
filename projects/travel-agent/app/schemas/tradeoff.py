from pydantic import BaseModel


class TradeoffOption(BaseModel):
    strategy: str
    price_delta: int
    leave_cost: float
    fatigue_cost: int
    usable_time_hours: int
    summary: str


class ReturnTradeoff(BaseModel):
    destination: str
    options: list[TradeoffOption]
