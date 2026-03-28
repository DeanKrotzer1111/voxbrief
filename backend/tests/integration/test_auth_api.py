"""Integration tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestAuthEndpoints:
    async def test_register_success(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "new@example.com",
                "full_name": "New User",
                "password": "strongpass123",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["user"]["email"] == "new@example.com"
        assert data["token_type"] == "bearer"

    async def test_register_duplicate_email(self, client: AsyncClient, test_user) -> None:
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "testuser@example.com",
                "full_name": "Duplicate",
                "password": "password123",
            },
        )
        assert response.status_code == 409

    async def test_login_success(self, client: AsyncClient, test_user) -> None:
        response = await client.post(
            "/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["user"]["full_name"] == "Test User"

    async def test_login_wrong_password(self, client: AsyncClient, test_user) -> None:
        response = await client.post(
            "/api/auth/login",
            json={"email": "testuser@example.com", "password": "wrongpassword"},
        )
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/auth/login",
            json={"email": "ghost@example.com", "password": "password"},
        )
        assert response.status_code == 401

    async def test_get_profile(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.get("/api/auth/me")
        assert response.status_code == 200
        assert response.json()["email"] == "testuser@example.com"

    async def test_get_profile_unauthenticated(self, client: AsyncClient) -> None:
        response = await client.get("/api/auth/me")
        assert response.status_code == 403  # No bearer token

    async def test_update_profile(self, authenticated_client: AsyncClient) -> None:
        response = await authenticated_client.patch(
            "/api/auth/me",
            json={"full_name": "Updated Name"},
        )
        assert response.status_code == 200
        assert response.json()["full_name"] == "Updated Name"
