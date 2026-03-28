"""Speaker schemas."""

from pydantic import BaseModel


class SpeakerResponse(BaseModel):
    id: int
    meeting_id: int
    label: str
    identified_name: str | None
    user_id: int | None
    talk_time_seconds: float
    segment_count: int

    model_config = {"from_attributes": True}


class SpeakerUpdate(BaseModel):
    identified_name: str | None = None
    user_id: int | None = None
