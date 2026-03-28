"""Tests for Pydantic schema validation."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from backend.app.schemas.meeting import MeetingCreate, MeetingListResponse
from backend.app.schemas.action_item import ActionItemCreate, ActionItemResponse
from backend.app.schemas.search import SearchQuery, SearchResult
from backend.app.schemas.user import UserCreate


class TestUserSchemas:
    def test_user_create_valid(self) -> None:
        user = UserCreate(email="test@example.com", full_name="Test", password="secret123")
        assert user.email == "test@example.com"

    def test_user_create_invalid_email(self) -> None:
        with pytest.raises(ValidationError):
            UserCreate(email="not-an-email", full_name="Test", password="secret")


class TestMeetingSchemas:
    def test_meeting_create_minimal(self) -> None:
        m = MeetingCreate(title="Standup")
        assert m.title == "Standup"
        assert m.description is None
        assert m.team_id is None

    def test_meeting_create_full(self) -> None:
        m = MeetingCreate(
            title="Sprint Review",
            description="End of sprint",
            team_id=5,
            scheduled_start=datetime(2026, 3, 28, 10, 0, tzinfo=timezone.utc),
        )
        assert m.team_id == 5

    def test_meeting_list_response(self) -> None:
        m = MeetingListResponse(
            id=1,
            title="Test",
            description=None,
            status="completed",
            duration_seconds=300,
            owner_id=1,
            team_id=None,
            created_at=datetime.now(timezone.utc),
        )
        assert m.id == 1


class TestActionItemSchemas:
    def test_action_item_create_defaults(self) -> None:
        a = ActionItemCreate(title="Fix the bug")
        assert a.priority.value == "medium"
        assert a.due_date is None

    def test_action_item_create_with_all_fields(self) -> None:
        a = ActionItemCreate(
            title="Deploy",
            description="Deploy to production",
            assignee_id=3,
            priority="high",
            due_date=datetime(2026, 4, 1, tzinfo=timezone.utc),
        )
        assert a.priority.value == "high"


class TestSearchSchemas:
    def test_search_query_defaults(self) -> None:
        q = SearchQuery(query="quarterly results")
        assert q.limit == 10
        assert q.meeting_id is None

    def test_search_result(self) -> None:
        r = SearchResult(
            meeting_id=1,
            meeting_title="Q1 Review",
            segment_text="Revenue grew by 20%",
            speaker_label="Speaker 1",
            start_time=45.0,
            end_time=52.0,
            relevance_score=0.95,
        )
        assert r.relevance_score == 0.95
