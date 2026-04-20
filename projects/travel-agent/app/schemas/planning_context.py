from pydantic import BaseModel, Field

from app.schemas.intent import TripPlanningIntent
from app.schemas.profile import UserTravelProfile


class RuntimeContext(BaseModel):
    source: str = "web_ui"
    current_month: str | None = None
    calendar_free_weekends: list[str] = Field(default_factory=list)


class TravelPlanningContext(BaseModel):
    intent: TripPlanningIntent
    user_profile: UserTravelProfile
    runtime_context: RuntimeContext
