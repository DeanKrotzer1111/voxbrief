"""Tests for SQLAlchemy model definitions and enums."""

import pytest

from backend.app.models.action_item import ActionItemPriority, ActionItemStatus
from backend.app.models.meeting import MeetingStatus


class TestMeetingStatus:
    def test_all_statuses_defined(self) -> None:
        statuses = [s.value for s in MeetingStatus]
        assert "uploading" in statuses
        assert "processing" in statuses
        assert "transcribing" in statuses
        assert "summarizing" in statuses
        assert "completed" in statuses
        assert "failed" in statuses

    def test_status_is_string_enum(self) -> None:
        assert isinstance(MeetingStatus.COMPLETED, str)
        assert MeetingStatus.COMPLETED == "completed"


class TestActionItemStatus:
    def test_all_statuses_defined(self) -> None:
        assert ActionItemStatus.PENDING == "pending"
        assert ActionItemStatus.IN_PROGRESS == "in_progress"
        assert ActionItemStatus.COMPLETED == "completed"
        assert ActionItemStatus.CANCELLED == "cancelled"


class TestActionItemPriority:
    def test_all_priorities_defined(self) -> None:
        assert ActionItemPriority.LOW == "low"
        assert ActionItemPriority.MEDIUM == "medium"
        assert ActionItemPriority.HIGH == "high"
        assert ActionItemPriority.CRITICAL == "critical"

    def test_priority_ordering_by_value(self) -> None:
        priorities = [p.value for p in ActionItemPriority]
        assert priorities == ["low", "medium", "high", "critical"]
