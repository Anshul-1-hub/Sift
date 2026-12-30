from pydantic import BaseModel
from typing import Literal, Optional

class ExtractedReport(BaseModel):
    need: list[Literal["rescue", "medical", "food_water", "shelter", "other", "unclear", "none"]]
    message_type: Literal["request", "offer", "rumor", "info", "unknown"]
    people_count: Optional[int] = None
    location_raw: Optional[str] = None
    urgency: Literal["high", "medium", "low", "unknown"]
    needs_review: bool
    reason: str
