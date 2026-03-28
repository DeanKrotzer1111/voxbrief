"""Integration tests for transcript endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestTranscriptsEndpoints:
    async def test_get_transcript_not_ready(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/meetings", json={"title": "No transcript yet"}
        )
        meeting_id = create_resp.json()["id"]

        response = await authenticated_client.get(f"/api/transcripts/{meeting_id}")
        assert response.status_code == 404
        assert "not yet available" in response.json()["detail"]

    async def test_get_transcript_meeting_not_found(
        self, authenticated_client: AsyncClient
    ) -> None:
        response = await authenticated_client.get("/api/transcripts/99999")
        assert response.status_code == 404
