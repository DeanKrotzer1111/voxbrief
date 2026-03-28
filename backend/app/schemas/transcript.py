"""Transcript schemas."""

from datetime import datetime

from pydantic import BaseModel


class TranscriptSegmentResponse(BaseModel):
    id: int
    speaker_label: str
    speaker_id: int | None
    text: str
    start_time: float
    end_time: float
    confidence: float
    segment_index: int

    model_config = {"from_attributes": True}


class TranscriptResponse(BaseModel):
    id: int
    meeting_id: int
    full_text: str
    language: str
    model_used: str
    segments: list[TranscriptSegmentResponse]
    created_at: datetime

    model_config = {"from_attributes": True}


class TranscriptStreamMessage(BaseModel):
    """WebSocket message for real-time transcription updates."""

    type: str  # "segment", "final", "error"
    segment: TranscriptSegmentResponse | None = None
    message: str | None = None
