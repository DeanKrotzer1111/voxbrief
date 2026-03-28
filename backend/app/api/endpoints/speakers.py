"""Speaker management endpoints."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from backend.app.core.deps import CurrentUser, DbSession
from backend.app.models.meeting import Meeting
from backend.app.models.speaker import Speaker
from backend.app.schemas.speaker import SpeakerResponse, SpeakerUpdate

router = APIRouter()


@router.get("/{meeting_id}", response_model=list[SpeakerResponse])
async def list_speakers(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> list[SpeakerResponse]:
    """List all identified speakers in a meeting."""
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    result = await db.execute(
        select(Speaker).where(Speaker.meeting_id == meeting_id).order_by(Speaker.label)
    )
    speakers = result.scalars().all()
    return [SpeakerResponse.model_validate(s) for s in speakers]


@router.patch("/{speaker_id}", response_model=SpeakerResponse)
async def update_speaker(
    speaker_id: int,
    payload: SpeakerUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> SpeakerResponse:
    """Identify a speaker by name or link to a user account."""
    result = await db.execute(
        select(Speaker)
        .join(Meeting)
        .where(Speaker.id == speaker_id, Meeting.owner_id == current_user.id)
    )
    speaker = result.scalar_one_or_none()
    if speaker is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Speaker not found")

    if payload.identified_name is not None:
        speaker.identified_name = payload.identified_name
    if payload.user_id is not None:
        speaker.user_id = payload.user_id

    await db.flush()
    await db.refresh(speaker)
    return SpeakerResponse.model_validate(speaker)
