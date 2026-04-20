from pydantic import BaseModel


class TripPlanningIntent(BaseModel):
    target_window: str = "next_30_days"
    override_budget_eur: int | None = None
    must_not_take_leave: bool = False
    wants_relaxing_trip: bool = False
    special_context: str | None = None
