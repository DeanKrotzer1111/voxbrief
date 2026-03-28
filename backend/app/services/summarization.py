"""Meeting summarization service using LLMs."""

from __future__ import annotations

import json
import logging
from typing import Any

import openai
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.models.action_item import ActionItem, ActionItemPriority
from backend.app.models.decision import Decision
from backend.app.models.meeting import Meeting, MeetingStatus
from backend.app.models.summary import Summary
from backend.app.models.transcript import Transcript

logger = logging.getLogger(__name__)

SUMMARY_SYSTEM_PROMPT = """You are an expert meeting analyst. Given a meeting transcript, produce a structured JSON response with:
1. "executive_summary": A concise 2-4 sentence summary of the meeting.
2. "key_points": A JSON array of 3-7 key takeaway strings.
3. "topics_discussed": A JSON array of topic strings covered in the meeting.
4. "sentiment": One of "positive", "neutral", "negative", or "mixed".
5. "action_items": A JSON array of objects with keys: "title", "description", "assignee" (speaker name or null), "priority" ("low","medium","high","critical"), "source_text".
6. "decisions": A JSON array of objects with keys: "title", "description", "decided_by" (speaker name or null), "category", "source_text".

Return ONLY valid JSON. No markdown, no explanation."""

SUMMARY_USER_TEMPLATE = """Here is the meeting transcript:

Title: {title}

{transcript}

Analyze this transcript and return the structured JSON as specified."""


class SummarizationService:
    """Generates meeting summaries, extracts action items, and detects decisions."""

    def __init__(self) -> None:
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

    def _format_transcript_for_prompt(self, transcript: Transcript) -> str:
        """Format transcript segments into a readable string for the LLM."""
        lines: list[str] = []
        for seg in transcript.segments:
            timestamp = f"[{seg.start_time:.1f}s]"
            lines.append(f"{timestamp} {seg.speaker_label}: {seg.text}")
        return "\n".join(lines)

    async def generate_summary(
        self,
        transcript_text: str,
        meeting_title: str,
    ) -> dict[str, Any]:
        """Call the LLM to generate a structured meeting summary."""
        user_prompt = SUMMARY_USER_TEMPLATE.format(
            title=meeting_title,
            transcript=transcript_text,
        )

        response = await self.client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content or "{}"
        return json.loads(content)

    async def process_meeting_summary(
        self,
        db: AsyncSession,
        meeting_id: int,
    ) -> Summary:
        """Generate summary, extract action items and decisions for a meeting."""
        result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
        meeting = result.scalar_one()

        result = await db.execute(
            select(Transcript).where(Transcript.meeting_id == meeting_id)
        )
        transcript = result.scalar_one_or_none()
        if transcript is None:
            raise ValueError(f"No transcript found for meeting {meeting_id}")

        try:
            transcript_text = self._format_transcript_for_prompt(transcript)
            analysis = await self.generate_summary(transcript_text, meeting.title)

            # Create Summary
            summary = Summary(
                meeting_id=meeting_id,
                executive_summary=analysis.get("executive_summary", ""),
                key_points=json.dumps(analysis.get("key_points", [])),
                topics_discussed=json.dumps(analysis.get("topics_discussed", [])),
                sentiment=analysis.get("sentiment"),
                model_used=settings.openai_model,
            )
            db.add(summary)

            # Create Action Items
            priority_map = {
                "low": ActionItemPriority.LOW,
                "medium": ActionItemPriority.MEDIUM,
                "high": ActionItemPriority.HIGH,
                "critical": ActionItemPriority.CRITICAL,
            }
            for item_data in analysis.get("action_items", []):
                priority_str = item_data.get("priority", "medium").lower()
                action = ActionItem(
                    meeting_id=meeting_id,
                    title=item_data.get("title", "Untitled"),
                    description=item_data.get("description"),
                    priority=priority_map.get(priority_str, ActionItemPriority.MEDIUM),
                    source_text=item_data.get("source_text"),
                )
                db.add(action)

            # Create Decisions
            for dec_data in analysis.get("decisions", []):
                decision = Decision(
                    meeting_id=meeting_id,
                    title=dec_data.get("title", "Untitled"),
                    description=dec_data.get("description", ""),
                    decided_by=dec_data.get("decided_by"),
                    category=dec_data.get("category"),
                    source_text=dec_data.get("source_text"),
                )
                db.add(decision)

            meeting.status = MeetingStatus.COMPLETED
            await db.flush()

            logger.info(
                "Summarization complete for meeting %d: %d actions, %d decisions",
                meeting_id,
                len(analysis.get("action_items", [])),
                len(analysis.get("decisions", [])),
            )
            return summary

        except Exception:
            meeting.status = MeetingStatus.FAILED
            await db.flush()
            logger.exception("Summarization failed for meeting %d", meeting_id)
            raise


summarization_service = SummarizationService()
