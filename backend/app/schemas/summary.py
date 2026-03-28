"""Summary schemas."""

from datetime import datetime

from pydantic import BaseModel


class SummaryResponse(BaseModel):
    id: int
    meeting_id: int
    executive_summary: str
    key_points: str  # JSON string of list
    topics_discussed: str  # JSON string of list
    sentiment: str | None
    model_used: str
    created_at: datetime

    model_config = {"from_attributes": True}
