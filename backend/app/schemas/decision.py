"""Decision schemas."""

from datetime import datetime

from pydantic import BaseModel


class DecisionResponse(BaseModel):
    id: int
    meeting_id: int
    title: str
    description: str
    decided_by: str | None
    category: str | None
    source_text: str | None
    source_timestamp: float | None
    created_at: datetime

    model_config = {"from_attributes": True}
