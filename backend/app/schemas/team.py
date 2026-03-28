"""Team schemas."""

from datetime import datetime

from pydantic import BaseModel

from backend.app.schemas.user import UserResponse


class TeamCreate(BaseModel):
    name: str
    description: str | None = None
    member_ids: list[int] = []


class TeamUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class TeamResponse(BaseModel):
    id: int
    name: str
    description: str | None
    members: list[UserResponse]
    created_at: datetime

    model_config = {"from_attributes": True}


class TeamDashboard(BaseModel):
    team_id: int
    team_name: str
    total_meetings: int
    total_action_items: int
    completed_action_items: int
    completion_rate: float
    total_decisions: int
    average_meeting_duration: float | None
