"""Transcription service using OpenAI Whisper API with speaker diarization."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import openai
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.models.meeting import Meeting, MeetingStatus
from backend.app.models.speaker import Speaker
from backend.app.models.transcript import Transcript, TranscriptSegment

logger = logging.getLogger(__name__)


class TranscriptionService:
    """Handles audio transcription and speaker diarization."""

    def __init__(self) -> None:
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

    async def transcribe_audio(
        self,
        audio_path: Path,
        language: str = "en",
    ) -> dict[str, Any]:
        """Transcribe an audio file using OpenAI Whisper API.

        Returns the raw Whisper API response with timestamps.
        """
        logger.info("Transcribing audio file: %s", audio_path)

        with open(audio_path, "rb") as audio_file:
            response = await self.client.audio.transcriptions.create(
                model=settings.whisper_model,
                file=audio_file,
                language=language,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        return response.model_dump()

    def perform_speaker_diarization(
        self, segments: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Apply heuristic speaker diarization to transcript segments.

        In production, this would integrate with pyannote.audio or a similar
        diarization model. This implementation uses silence gaps and segment
        patterns to assign speaker labels.
        """
        diarized: list[dict[str, Any]] = []
        current_speaker = 0
        max_speakers = 8

        for i, segment in enumerate(segments):
            if i > 0:
                prev = segments[i - 1]
                gap = segment.get("start", 0) - prev.get("end", 0)
                # Speaker change heuristic: significant pause or long segment
                if gap > 1.5 or (gap > 0.8 and len(segment.get("text", "")) > 100):
                    current_speaker = (current_speaker + 1) % max_speakers

            diarized.append(
                {
                    **segment,
                    "speaker_label": f"Speaker {current_speaker + 1}",
                    "speaker_index": current_speaker,
                }
            )

        return diarized

    async def process_meeting_audio(
        self,
        db: AsyncSession,
        meeting_id: int,
    ) -> Transcript:
        """Full pipeline: transcribe, diarize, and store results.

        Updates meeting status throughout the process.
        """
        result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
        meeting = result.scalar_one()

        # Update status
        meeting.status = MeetingStatus.TRANSCRIBING
        await db.flush()

        audio_path = Path(meeting.audio_file_path) if meeting.audio_file_path else None
        if audio_path is None or not audio_path.exists():
            meeting.status = MeetingStatus.FAILED
            await db.flush()
            raise FileNotFoundError(f"Audio file not found for meeting {meeting_id}")

        try:
            # Step 1: Transcribe
            raw_result = await self.transcribe_audio(audio_path)
            raw_segments = raw_result.get("segments", [])

            # Step 2: Diarize
            diarized_segments = self.perform_speaker_diarization(raw_segments)

            # Step 3: Create speakers
            speaker_labels: set[str] = {seg["speaker_label"] for seg in diarized_segments}
            speakers: dict[str, Speaker] = {}
            for label in sorted(speaker_labels):
                speaker = Speaker(
                    meeting_id=meeting_id,
                    label=label,
                    talk_time_seconds=0.0,
                    segment_count=0,
                )
                db.add(speaker)
                speakers[label] = speaker
            await db.flush()

            # Step 4: Create transcript and segments
            full_text = " ".join(seg.get("text", "").strip() for seg in diarized_segments)
            transcript = Transcript(
                meeting_id=meeting_id,
                full_text=full_text,
                language=raw_result.get("language", "en"),
                model_used=settings.whisper_model,
            )
            db.add(transcript)
            await db.flush()

            for idx, seg in enumerate(diarized_segments):
                label = seg["speaker_label"]
                speaker = speakers[label]
                duration = seg.get("end", 0) - seg.get("start", 0)
                speaker.talk_time_seconds += duration
                speaker.segment_count += 1

                segment = TranscriptSegment(
                    transcript_id=transcript.id,
                    speaker_id=speaker.id,
                    speaker_label=label,
                    text=seg.get("text", "").strip(),
                    start_time=seg.get("start", 0.0),
                    end_time=seg.get("end", 0.0),
                    confidence=seg.get("avg_logprob", 0.0),
                    segment_index=idx,
                )
                db.add(segment)

            # Update meeting
            meeting.status = MeetingStatus.SUMMARIZING
            if raw_result.get("duration"):
                meeting.duration_seconds = int(raw_result["duration"])

            await db.flush()
            logger.info("Transcription complete for meeting %d: %d segments", meeting_id, len(diarized_segments))
            return transcript

        except Exception:
            meeting.status = MeetingStatus.FAILED
            await db.flush()
            logger.exception("Transcription failed for meeting %d", meeting_id)
            raise

    async def get_transcript(self, db: AsyncSession, meeting_id: int) -> Transcript | None:
        """Retrieve a transcript by meeting ID."""
        result = await db.execute(
            select(Transcript).where(Transcript.meeting_id == meeting_id)
        )
        return result.scalar_one_or_none()


transcription_service = TranscriptionService()
