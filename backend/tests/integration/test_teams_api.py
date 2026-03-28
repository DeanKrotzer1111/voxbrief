"""Integration tests for team endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestTeamsEndpoints:
    async def test_create_team(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.post(
            "/api/teams",
            json={"name": "Engineering", "description": "The eng team"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Engineering"
        assert len(data["members"]) >= 1  # Creator is auto-added

    async def test_list_teams(self, authenticated_client: AsyncClient) -> None:
        await authenticated_client.post("/api/teams", json={"name": "Team Alpha"})

        response = await authenticated_client.get("/api/teams")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_update_team(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/teams", json={"name": "Old Name"}
        )
        team_id = create_resp.json()["id"]

        response = await authenticated_client.patch(
            f"/api/teams/{team_id}",
            json={"name": "New Name"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New Name"

    async def test_team_dashboard(self, authenticated_client: AsyncClient) -> None:
        create_resp = await authenticated_client.post(
            "/api/teams", json={"name": "Dashboard Team"}
        )
        team_id = create_resp.json()["id"]

        response = await authenticated_client.get(f"/api/teams/{team_id}/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["team_name"] == "Dashboard Team"
        assert data["total_meetings"] == 0
        assert data["completion_rate"] == 0.0
