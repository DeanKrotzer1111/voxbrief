"""WebSocket endpoint for real-time transcription streaming."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect
from jose import JWTError

from backend.app.core.security import decode_access_token

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages active WebSocket connections grouped by meeting ID."""

    def __init__(self) -> None:
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, meeting_id: int) -> None:
        await websocket.accept()
        if meeting_id not in self.active_connections:
            self.active_connections[meeting_id] = []
        self.active_connections[meeting_id].append(websocket)
        logger.info("WebSocket connected for meeting %d", meeting_id)

    def disconnect(self, websocket: WebSocket, meeting_id: int) -> None:
        if meeting_id in self.active_connections:
            self.active_connections[meeting_id].remove(websocket)
            if not self.active_connections[meeting_id]:
                del self.active_connections[meeting_id]
        logger.info("WebSocket disconnected for meeting %d", meeting_id)

    async def broadcast_to_meeting(self, meeting_id: int, message: dict[str, Any]) -> None:
        """Send a message to all connected clients for a meeting."""
        connections = self.active_connections.get(meeting_id, [])
        disconnected: list[WebSocket] = []
        for connection in connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        for conn in disconnected:
            self.disconnect(conn, meeting_id)

    async def send_transcription_segment(
        self,
        meeting_id: int,
        speaker_label: str,
        text: str,
        start_time: float,
        end_time: float,
    ) -> None:
        """Send a real-time transcription segment to connected clients."""
        await self.broadcast_to_meeting(
            meeting_id,
            {
                "type": "segment",
                "segment": {
                    "speaker_label": speaker_label,
                    "text": text,
                    "start_time": start_time,
                    "end_time": end_time,
                },
            },
        )


manager = ConnectionManager()


def authenticate_websocket(token: str) -> int | None:
    """Validate a JWT token from WebSocket query params. Returns user_id or None."""
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        return int(user_id) if user_id else None
    except (JWTError, ValueError):
        return None


async def websocket_transcription(websocket: WebSocket, meeting_id: int) -> None:
    """Handle a WebSocket connection for real-time transcription updates.

    Clients connect to /ws/transcription/{meeting_id}?token=<jwt>
    """
    token = websocket.query_params.get("token", "")
    user_id = authenticate_websocket(token)
    if user_id is None:
        await websocket.close(code=4001, reason="Authentication required")
        return

    await manager.connect(websocket, meeting_id)
    try:
        while True:
            # Keep connection alive; clients receive broadcasts
            data = await websocket.receive_text()
            # Could handle client-side commands here
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, meeting_id)
    except Exception:
        manager.disconnect(websocket, meeting_id)
        logger.exception("WebSocket error for meeting %d", meeting_id)
