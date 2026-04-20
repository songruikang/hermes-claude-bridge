from pydantic import BaseModel, Field


class TravelRequest(BaseModel):
    origin: str = Field(default="LON")
    max_budget_eur: int = Field(default=250, ge=50)
    min_days: int = Field(default=2, ge=2, le=4)
    max_days: int = Field(default=4, ge=2, le=4)
    allow_monday_leave: bool = True
    red_eye_tolerance: str = Field(default="low")
    pace_preference: str = Field(default="medium")
