from pydantic import BaseModel, Field


class UserTravelProfile(BaseModel):
    home_airport: str = Field(default="LON")
    default_budget_eur: int = Field(default=250, ge=50)
    allow_monday_leave_default: bool = True
    red_eye_tolerance: str = Field(default="low")
    pace_preference: str = Field(default="medium")
    travel_style_tags: list[str] = Field(default_factory=list)
    hard_dislikes: list[str] = Field(default_factory=list)
    return_strategy_bias: str = Field(default="sunday_night")
