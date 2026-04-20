from pydantic import BaseModel


class TripCandidate(BaseModel):
    destination: str
    score: int
    cost_score: int
    time_score: int
    fatigue_score: int
    weekend_playability_score: int
    explanations: list[str]
