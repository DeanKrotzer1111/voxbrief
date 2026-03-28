"""Tests for the Google Calendar service stub."""

import pytest

from backend.app.services.calendar import CalendarService


class TestCalendarService:
    def setup_method(self) -> None:
        self.service = CalendarService()

    def test_get_auth_url_contains_required_params(self) -> None:
        url = self.service.get_auth_url()
        assert "client_id" in url
        assert "redirect_uri" in url
        assert "response_type=code" in url
        assert "calendar.readonly" in url

    @pytest.mark.asyncio
    async def test_list_upcoming_events_returns_empty(self) -> None:
        events = await self.service.list_upcoming_events("fake-token")
        assert events == []

    @pytest.mark.asyncio
    async def test_get_event_returns_none(self) -> None:
        event = await self.service.get_event("fake-token", "event-123")
        assert event is None
