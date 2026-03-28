"""Action item schemas."""

from datetime import datetime

from pydantic import BaseModel

from backend.app.models.action_item import ActionItemPriority, ActionItemStatus


class ActionItemCreate(BaseModel):
    title: str
    description: str | None = None
    assignee_id: int | None = None
    priority: ActionItemPriority = ActionItemPriority.MEDIUM
    due_date: datetime | None = None


class ActionItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: ActionItemStatus | None = None
    priority: ActionItemPriority | None = None
    assignee_id: int | None = None
    due_date: datetime | None = None


class ActionItemResponse(BaseModel):
    id: int
    meeting_id: int
    title: str
    description: str | None
    status: ActionItemStatus
    priority: ActionItemPriority
    assignee_id: int | None
    assignee_name: str | None = None
    due_date: datetime | None
    source_text: str | None
    source_timestamp: float | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class ActionItemListPaginated(BaseModel):
    items: list[ActionItemResponse]
    total: int
    page: int
    per_page: int
