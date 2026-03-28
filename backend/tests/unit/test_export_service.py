"""Tests for the export/report generation service."""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.app.services.export import ExportService


class TestExportService:
    def setup_method(self) -> None:
        self.service = ExportService()

    def test_build_context_with_full_meeting(self) -> None:
        meeting = MagicMock()
        meeting.title = "Sprint Review"
        meeting.duration_seconds = 3661
        meeting.status.value = "completed"
        meeting.created_at = MagicMock()
        meeting.created_at.strftime.return_value = "March 28, 2026"

        summary = MagicMock()
        summary.executive_summary = "We reviewed the sprint."
        summary.key_points = json.dumps(["Point 1", "Point 2"])
        summary.topics_discussed = json.dumps(["Topic A"])
        meeting.summary = summary

        transcript = MagicMock()
        transcript.segments = []
        meeting.transcript = transcript
        meeting.action_items = []
        meeting.decisions = []

        ctx = self.service._build_context(meeting)

        assert ctx["duration_display"] == "1h 1m 1s"
        assert ctx["key_points"] == ["Point 1", "Point 2"]
        assert ctx["topics"] == ["Topic A"]

    def test_build_context_no_summary(self) -> None:
        meeting = MagicMock()
        meeting.duration_seconds = 60
        meeting.summary = None
        meeting.transcript = None
        meeting.action_items = []
        meeting.decisions = []

        ctx = self.service._build_context(meeting)
        assert ctx["key_points"] == []
        assert ctx["topics"] == []
        assert ctx["segments"] == []

    def test_build_context_zero_duration(self) -> None:
        meeting = MagicMock()
        meeting.duration_seconds = 0
        meeting.summary = None
        meeting.transcript = None
        meeting.action_items = []
        meeting.decisions = []

        ctx = self.service._build_context(meeting)
        assert ctx["duration_display"] == "0m 0s"

    def test_build_context_invalid_json_in_summary(self) -> None:
        meeting = MagicMock()
        meeting.duration_seconds = 100
        meeting.transcript = None
        meeting.action_items = []
        meeting.decisions = []

        summary = MagicMock()
        summary.key_points = "not valid json"
        summary.topics_discussed = "also invalid"
        meeting.summary = summary

        ctx = self.service._build_context(meeting)
        assert ctx["key_points"] == []
        assert ctx["topics"] == []
