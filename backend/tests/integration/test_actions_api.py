"""Integration tests for action item endpoints."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.action_item import ActionItem, ActionItemPriority, ActionItemStatus
from backend.app.models.meeting import Meeting


@pytest.mark.asyncio
class TestActionItemsEndpoints:
    async def _create_meeting(self, client: AsyncClient) -> int:
        response = await client.post("/api/meetings", json={"title": "Test Meeting"})
        return response.json()["id"]

    async def test_create_action_item(self, authenticated_client: AsyncClient) -> None:
        meeting_id = await self._create_meeting(authenticated_client)
        response = await authenticated_client.post(
            f"/api/actions/{meeting_id}",
            json={"title": "Deploy to staging", "priority": "high"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Deploy to staging"
        assert data["priority"] == "high"
        assert data["status"] == "pending"

    async def test_list_action_items_empty(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.get("/api/actions")
        assert response.status_code == 200
        assert response.json()["items"] == []

    async def test_list_action_items_with_meeting_filter(
        self, authenticated_client: AsyncClient
    ) -> None:
        m1 = await self._create_meeting(authenticated_client)
        m2 = await self._create_meeting(authenticated_client)
        await authenticated_client.post(f"/api/actions/{m1}", json={"title": "Action A"})
        await authenticated_client.post(f"/api/actions/{m2}", json={"title": "Action B"})

        response = await authenticated_client.get(f"/api/actions?meeting_id={m1}")
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Action A"

    async def test_update_action_item_status(self, authenticated_client: AsyncClient) -> None:
        meeting_id = await self._create_meeting(authenticated_client)
        create_resp = await authenticated_client.post(
            f"/api/actions/{meeting_id}",
            json={"title": "Review PR"},
        )
        action_id = create_resp.json()["id"]

        response = await authenticated_client.patch(
            f"/api/actions/{action_id}",
            json={"status": "completed"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert data["completed_at"] is not None

    async def test_reopen_completed_action_clears_timestamp(
        self, authenticated_client: AsyncClient
    ) -> None:
        meeting_id = await self._create_meeting(authenticated_client)
        create_resp = await authenticated_client.post(
            f"/api/actions/{meeting_id}", json={"title": "Task"}
        )
        action_id = create_resp.json()["id"]

        # Complete it
        await authenticated_client.patch(
            f"/api/actions/{action_id}", json={"status": "completed"}
        )
        # Reopen it
        response = await authenticated_client.patch(
            f"/api/actions/{action_id}", json={"status": "in_progress"}
        )
        assert response.json()["completed_at"] is None

    async def test_delete_action_item(self, authenticated_client: AsyncClient) -> None:
        meeting_id = await self._create_meeting(authenticated_client)
        create_resp = await authenticated_client.post(
            f"/api/actions/{meeting_id}", json={"title": "To Delete"}
        )
        action_id = create_resp.json()["id"]

        response = await authenticated_client.delete(f"/api/actions/{action_id}")
        assert response.status_code == 204
