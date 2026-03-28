"""Transcript retrieval endpoints."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from backend.app.core.deps import CurrentUser, DbSession
from backend.app.models.meeting import Meeting
from backend.app.models.transcript import Transcript
from backend.app.schemas.transcript import TranscriptResponse

router = APIRouter()


@router.get("/{meeting_id}", response_model=TranscriptResponse)
async def get_transcript(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> TranscriptResponse:
    """Get the full transcript for a meeting."""
    # Verify ownership
    result = await db.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.owner_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    result = await db.execute(
        select(Transcript).where(Transcript.meeting_id == meeting_id)
    )
    transcript = result.scalar_one_or_none()
    if transcript is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcript not yet available",
        )

    return TranscriptResponse.model_validate(transcript)
