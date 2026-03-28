"""Meeting schemas."""

from datetime import datetime

from pydantic import BaseModel

from backend.app.models.meeting import MeetingStatus


class MeetingCreate(BaseModel):
    title: str
    description: str | None = None
    team_id: int | None = None
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None


class MeetingUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    team_id: int | None = None
    status: MeetingStatus | None = None


class MeetingListResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: MeetingStatus
    duration_seconds: int | None
    owner_id: int
    team_id: int | None
    created_at: datetime
    speaker_count: int = 0
    action_item_count: int = 0

    model_config = {"from_attributes": True}


class MeetingDetailResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: MeetingStatus
    audio_file_path: str | None
    duration_seconds: int | None
    scheduled_start: datetime | None
    scheduled_end: datetime | None
    owner_id: int
    team_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MeetingListPaginated(BaseModel):
    items: list[MeetingListResponse]
    total: int
    page: int
    per_page: int
    pages: int
