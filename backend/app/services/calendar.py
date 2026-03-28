"""Google Calendar integration service (stub for API integration)."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import httpx

from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class CalendarEvent:
    """Represents a calendar event."""

    def __init__(
        self,
        event_id: str,
        title: str,
        start: datetime,
        end: datetime,
        attendees: list[str] | None = None,
        description: str | None = None,
        meeting_link: str | None = None,
    ) -> None:
        self.event_id = event_id
        self.title = title
        self.start = start
        self.end = end
        self.attendees = attendees or []
        self.description = description
        self.meeting_link = meeting_link


class CalendarService:
    """Google Calendar API integration for syncing meetings.

    This is a stub implementation. In production, replace with actual
    Google Calendar API calls using the google-api-python-client library.
    """

    BASE_URL = "https://www.googleapis.com/calendar/v3"

    def __init__(self) -> None:
        self.client_id = settings.google_client_id
        self.client_secret = settings.google_client_secret
        self.redirect_uri = settings.google_redirect_uri

    def get_auth_url(self) -> str:
        """Generate the OAuth2 authorization URL for Google Calendar."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "https://www.googleapis.com/auth/calendar.readonly",
            "access_type": "offline",
            "prompt": "consent",
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"https://accounts.google.com/o/oauth2/v2/auth?{query}"

    async def exchange_code(self, code: str) -> dict[str, Any]:
        """Exchange an authorization code for access and refresh tokens."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": self.redirect_uri,
                },
            )
            response.raise_for_status()
            return response.json()

    async def list_upcoming_events(
        self,
        access_token: str,
        max_results: int = 10,
    ) -> list[CalendarEvent]:
        """Fetch upcoming calendar events.

        Stub: returns empty list. Connect to Google Calendar API in production.
        """
        logger.info("Calendar sync requested (stub - returning empty list)")
        # In production:
        # async with httpx.AsyncClient() as client:
        #     response = await client.get(
        #         f"{self.BASE_URL}/calendars/primary/events",
        #         headers={"Authorization": f"Bearer {access_token}"},
        #         params={"maxResults": max_results, "orderBy": "startTime", "singleEvents": True},
        #     )
        #     ...
        return []

    async def get_event(self, access_token: str, event_id: str) -> CalendarEvent | None:
        """Fetch a single calendar event by ID. Stub implementation."""
        logger.info("Calendar event fetch requested: %s (stub)", event_id)
        return None


calendar_service = CalendarService()
