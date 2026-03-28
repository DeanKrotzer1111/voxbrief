"""Tests for WebSocket authentication logic."""

from backend.app.api.websocket import authenticate_websocket, ConnectionManager
from backend.app.core.security import create_access_token


class TestWebSocketAuth:
    def test_valid_token(self) -> None:
        token = create_access_token("42")
        user_id = authenticate_websocket(token)
        assert user_id == 42

    def test_invalid_token(self) -> None:
        user_id = authenticate_websocket("garbage-token")
        assert user_id is None

    def test_empty_token(self) -> None:
        user_id = authenticate_websocket("")
        assert user_id is None


class TestConnectionManager:
    def test_initial_state(self) -> None:
        mgr = ConnectionManager()
        assert mgr.active_connections == {}
