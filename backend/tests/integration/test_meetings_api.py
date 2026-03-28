"""Integration tests for meeting CRUD endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestMeetingsEndpoints:
    async def test_create_meeting(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.post(
            "/api/meetings",
            json={"title": "Sprint Planning", "description": "Plan the next sprint"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Sprint Planning"
        assert data["status"] == "uploading"

    async def test_list_meetings_empty(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.get("/api/meetings")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    async def test_list_meetings_with_data(self, authenticated_client: AsyncClient) -> None:
        await authenticated_client.post("/api/meetings", json={"title": "Meeting 1"})
        await authenticated_client.post("/api/meetings", json={"title": "Meeting 2"})

        response = await authenticated_client.get("/api/meetings")
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2

    async def test_get_meeting_by_id(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/meetings", json={"title": "Detailed Meeting"}
        )
        meeting_id = create_resp.json()["id"]

        response = await authenticated_client.get(f"/api/meetings/{meeting_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Detailed Meeting"

    async def test_get_meeting_not_found(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.get("/api/meetings/99999")
        assert response.status_code == 404

    async def test_update_meeting(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/meetings", json={"title": "Original"}
        )
        meeting_id = create_resp.json()["id"]

        response = await authenticated_client.patch(
            f"/api/meetings/{meeting_id}",
            json={"title": "Updated Title"},
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"

    async def test_delete_meeting(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/meetings", json={"title": "To Delete"}
        )
        meeting_id = create_resp.json()["id"]

        response = await authenticated_client.delete(f"/api/meetings/{meeting_id}")
        assert response.status_code == 204

        # Verify deleted
        response = await authenticated_client.get(f"/api/meetings/{meeting_id}")
        assert response.status_code == 404

    async def test_list_meetings_pagination(self, authenticated_client: AsyncClient) -> None:
        for i in range(5):
            await authenticated_client.post("/api/meetings", json={"title": f"Meeting {i}"})

        response = await authenticated_client.get("/api/meetings?page=1&per_page=2")
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5
        assert data["pages"] == 3

    async def test_list_meetings_search(self, authenticated_client: AsyncClient) -> None:
        await authenticated_client.post("/api/meetings", json={"title": "Sprint Review"})
        await authenticated_client.post("/api/meetings", json={"title": "Daily Standup"})

        response = await authenticated_client.get("/api/meetings?search=Sprint")
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Sprint Review"
