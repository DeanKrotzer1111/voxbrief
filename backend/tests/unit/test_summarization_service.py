"""Tests for summarization service prompt construction and parsing."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from backend.app.services.summarization import SummarizationService, SUMMARY_SYSTEM_PROMPT


class TestSummarizationService:
    def setup_method(self) -> None:
        self.service = SummarizationService()

    def test_system_prompt_requests_json(self) -> None:
        assert "JSON" in SUMMARY_SYSTEM_PROMPT
        assert "executive_summary" in SUMMARY_SYSTEM_PROMPT
        assert "key_points" in SUMMARY_SYSTEM_PROMPT
        assert "action_items" in SUMMARY_SYSTEM_PROMPT
        assert "decisions" in SUMMARY_SYSTEM_PROMPT

    def test_format_transcript_for_prompt(self) -> None:
        mock_transcript = MagicMock()
        seg1 = MagicMock()
        seg1.start_time = 0.0
        seg1.speaker_label = "Speaker 1"
        seg1.text = "Hello everyone"

        seg2 = MagicMock()
        seg2.start_time = 5.5
        seg2.speaker_label = "Speaker 2"
        seg2.text = "Hi there"

        mock_transcript.segments = [seg1, seg2]

        result = self.service._format_transcript_for_prompt(mock_transcript)
        assert "[0.0s] Speaker 1: Hello everyone" in result
        assert "[5.5s] Speaker 2: Hi there" in result

    @pytest.mark.asyncio
    async def test_generate_summary_calls_openai(self) -> None:
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_choice.message.content = json.dumps({
            "executive_summary": "Test summary",
            "key_points": ["Point 1"],
            "topics_discussed": ["Topic 1"],
            "sentiment": "neutral",
            "action_items": [],
            "decisions": [],
        })
        mock_response.choices = [mock_choice]

        self.service.client = MagicMock()
        self.service.client.chat.completions.create = AsyncMock(return_value=mock_response)

        result = await self.service.generate_summary("Test transcript text", "Test Meeting")

        assert result["executive_summary"] == "Test summary"
        assert result["sentiment"] == "neutral"
        assert isinstance(result["key_points"], list)

    @pytest.mark.asyncio
    async def test_generate_summary_handles_empty_response(self) -> None:
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_choice.message.content = None
        mock_response.choices = [mock_choice]

        self.service.client = MagicMock()
        self.service.client.chat.completions.create = AsyncMock(return_value=mock_response)

        result = await self.service.generate_summary("Text", "Title")
        assert result == {}
