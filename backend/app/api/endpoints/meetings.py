"""Meeting CRUD and audio upload endpoints."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select

from backend.app.core.config import settings
from backend.app.core.deps import CurrentUser, DbSession
from backend.app.models.meeting import Meeting, MeetingStatus
from backend.app.schemas.meeting import (
    MeetingCreate,
    MeetingDetailResponse,
    MeetingListPaginated,
    MeetingListResponse,
    MeetingUpdate,
)
from backend.app.services.audio import audio_processor
from backend.app.services.export import export_service

router = APIRouter()


@router.get("", response_model=MeetingListPaginated)
async def list_meetings(
    db: DbSession,
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status_filter: MeetingStatus | None = None,
    search: str | None = None,
) -> MeetingListPaginated:
    """List meetings owned by the current user with pagination and filters."""
    query = select(Meeting).where(Meeting.owner_id == current_user.id)

    if status_filter:
        query = query.where(Meeting.status == status_filter)
    if search:
        query = query.where(Meeting.title.ilike(f"%{search}%"))

    # Count
    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    # Paginate
    query = query.order_by(Meeting.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    meetings = result.scalars().all()

    items = [
        MeetingListResponse(
            id=m.id,
            title=m.title,
            description=m.description,
            status=m.status,
            duration_seconds=m.duration_seconds,
            owner_id=m.owner_id,
            team_id=m.team_id,
            created_at=m.created_at,
            speaker_count=len(m.speakers),
            action_item_count=len(m.action_items),
        )
        for m in meetings
    ]

    pages = max(1, (total + per_page - 1) // per_page)
    return MeetingListPaginated(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.post("", response_model=MeetingDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_meeting(
    payload: MeetingCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> MeetingDetailResponse:
    """Create a new meeting record."""
    meeting = Meeting(
        title=payload.title,
        description=payload.description,
        team_id=payload.team_id,
        scheduled_start=payload.scheduled_start,
        scheduled_end=payload.scheduled_end,
        owner_id=current_user.id,
    )
    db.add(meeting)
    await db.flush()
    await db.refresh(meeting)
    return MeetingDetailResponse.model_validate(meeting)


@router.get("/{meeting_id}", response_model=MeetingDetailResponse)
async def get_meeting(meeting_id: int, db: DbSession, current_user: CurrentUser) -> MeetingDetailResponse:
    """Get meeting details by ID."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    meeting = result.scalar_one_or_none()
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")
    return MeetingDetailResponse.model_validate(meeting)


@router.patch("/{meeting_id}", response_model=MeetingDetailResponse)
async def update_meeting(
    meeting_id: int,
    payload: MeetingUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> MeetingDetailResponse:
    """Update meeting metadata."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    meeting = result.scalar_one_or_none()
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(meeting, field, value)

    await db.flush()
    await db.refresh(meeting)
    return MeetingDetailResponse.model_validate(meeting)


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(meeting_id: int, db: DbSession, current_user: CurrentUser) -> None:
    """Delete a meeting and its associated data."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    meeting = result.scalar_one_or_none()
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")
    await db.delete(meeting)


@router.post("/{meeting_id}/upload", response_model=MeetingDetailResponse)
async def upload_audio(
    meeting_id: int,
    file: UploadFile,
    db: DbSession,
    current_user: CurrentUser,
) -> MeetingDetailResponse:
    """Upload an audio file for a meeting."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    meeting = result.scalar_one_or_none()
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    if not file.filename or not audio_processor.validate_file(file.filename, file.content_type):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported audio format")

    # Save file
    ext = Path(file.filename).suffix
    filename = f"{meeting_id}_{uuid.uuid4().hex}{ext}"
    file_path = settings.upload_path / filename

    with open(file_path, "wb") as buf:
        shutil.copyfileobj(file.file, buf)

    # Get duration
    duration = audio_processor.get_duration(file_path)

    meeting.audio_file_path = str(file_path)
    meeting.status = MeetingStatus.PROCESSING
    if duration:
        meeting.duration_seconds = int(duration)

    await db.flush()
    await db.refresh(meeting)
    return MeetingDetailResponse.model_validate(meeting)


@router.post("/{meeting_id}/process", response_model=MeetingDetailResponse)
async def process_meeting(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> MeetingDetailResponse:
    """Trigger the full processing pipeline for a meeting (transcribe + summarize)."""
    from backend.app.services.summarization import summarization_service
    from backend.app.services.transcription import transcription_service

    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    meeting = result.scalar_one_or_none()
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    if not meeting.audio_file_path:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No audio file uploaded")

    # Run transcription then summarization
    await transcription_service.process_meeting_audio(db, meeting_id)
    await summarization_service.process_meeting_summary(db, meeting_id)

    await db.refresh(meeting)
    return MeetingDetailResponse.model_validate(meeting)


@router.get("/{meeting_id}/export/markdown")
async def export_markdown(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> dict[str, str]:
    """Export meeting as Markdown."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    markdown = await export_service.export_markdown(db, meeting_id)
    return {"content": markdown, "format": "markdown"}


@router.get("/{meeting_id}/export/pdf")
async def export_pdf(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> dict[str, str]:
    """Export meeting as PDF (returns base64-encoded PDF)."""
    import base64

    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    pdf_bytes = await export_service.export_pdf(db, meeting_id)
    return {"content": base64.b64encode(pdf_bytes).decode(), "format": "pdf"}
