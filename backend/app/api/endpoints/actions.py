"""Action item CRUD endpoints."""

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from backend.app.core.deps import CurrentUser, DbSession
from backend.app.models.action_item import ActionItem, ActionItemStatus
from backend.app.models.meeting import Meeting
from backend.app.schemas.action_item import (
    ActionItemCreate,
    ActionItemListPaginated,
    ActionItemResponse,
    ActionItemUpdate,
)

router = APIRouter()


def _action_to_response(item: ActionItem) -> ActionItemResponse:
    return ActionItemResponse(
        id=item.id,
        meeting_id=item.meeting_id,
        title=item.title,
        description=item.description,
        status=item.status,
        priority=item.priority,
        assignee_id=item.assignee_id,
        assignee_name=item.assignee.full_name if item.assignee else None,
        due_date=item.due_date,
        source_text=item.source_text,
        source_timestamp=item.source_timestamp,
        created_at=item.created_at,
        completed_at=item.completed_at,
    )


@router.get("", response_model=ActionItemListPaginated)
async def list_action_items(
    db: DbSession,
    current_user: CurrentUser,
    meeting_id: int | None = None,
    status_filter: ActionItemStatus | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> ActionItemListPaginated:
    """List action items with optional filtering by meeting and status."""
    query = (
        select(ActionItem)
        .join(Meeting)
        .where(Meeting.owner_id == current_user.id)
    )

    if meeting_id is not None:
        query = query.where(ActionItem.meeting_id == meeting_id)
    if status_filter is not None:
        query = query.where(ActionItem.status == status_filter)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.order_by(ActionItem.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    items = result.scalars().all()

    return ActionItemListPaginated(
        items=[_action_to_response(i) for i in items],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.post("/{meeting_id}", response_model=ActionItemResponse, status_code=status.HTTP_201_CREATED)
async def create_action_item(
    meeting_id: int,
    payload: ActionItemCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ActionItemResponse:
    """Manually create an action item for a meeting."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    action = ActionItem(
        meeting_id=meeting_id,
        title=payload.title,
        description=payload.description,
        assignee_id=payload.assignee_id,
        priority=payload.priority,
        due_date=payload.due_date,
    )
    db.add(action)
    await db.flush()
    await db.refresh(action)
    return _action_to_response(action)


@router.patch("/{action_id}", response_model=ActionItemResponse)
async def update_action_item(
    action_id: int,
    payload: ActionItemUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> ActionItemResponse:
    """Update an action item's status, priority, assignee, etc."""
    result = await db.execute(
        select(ActionItem)
        .join(Meeting)
        .where(ActionItem.id == action_id, Meeting.owner_id == current_user.id)
    )
    action = result.scalar_one_or_none()
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action item not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(action, field, value)

    # Track completion timestamp
    if payload.status == ActionItemStatus.COMPLETED and action.completed_at is None:
        action.completed_at = datetime.now(timezone.utc)
    elif payload.status and payload.status != ActionItemStatus.COMPLETED:
        action.completed_at = None

    await db.flush()
    await db.refresh(action)
    return _action_to_response(action)


@router.delete("/{action_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_action_item(
    action_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> None:
    """Delete an action item."""
    result = await db.execute(
        select(ActionItem)
        .join(Meeting)
        .where(ActionItem.id == action_id, Meeting.owner_id == current_user.id)
    )
    action = result.scalar_one_or_none()
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action item not found")
    await db.delete(action)
