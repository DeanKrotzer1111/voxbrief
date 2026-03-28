"""Integration tests for speaker endpoints."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.meeting import Meeting
from backend.app.models.speaker import Speaker


@pytest.mark.asyncio
class TestSpeakersEndpoints:
    async def test_list_speakers_empty(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/meetings", json={"title": "No speakers meeting"}
        )
        meeting_id = create_resp.json()["id"]

        response = await authenticated_client.get(f"/api/speakers/{meeting_id}")
        assert response.status_code == 200
        assert response.json() == []

    async def test_list_speakers_not_found(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.get("/api/speakers/99999")
        assert response.status_code == 404
