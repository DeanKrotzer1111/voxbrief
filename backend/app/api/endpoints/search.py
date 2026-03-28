"""Semantic search endpoints."""

from fastapi import APIRouter

from backend.app.core.deps import CurrentUser, DbSession
from backend.app.schemas.search import SearchQuery, SearchResponse
from backend.app.services.search import search_service

router = APIRouter()


@router.post("", response_model=SearchResponse)
async def search_meetings(
    payload: SearchQuery,
    db: DbSession,
    current_user: CurrentUser,
) -> SearchResponse:
    """Perform semantic search across all meeting transcripts."""
    results = await search_service.search(
        query=payload.query,
        meeting_id=payload.meeting_id,
        limit=payload.limit,
    )
    return SearchResponse(
        query=payload.query,
        results=results,
        total=len(results),
    )


@router.post("/index/{meeting_id}")
async def index_meeting(
    meeting_id: int,
    db: DbSession,
    current_user: CurrentUser,
) -> dict[str, int]:
    """Manually trigger indexing of a meeting's transcript for search."""
    count = await search_service.index_transcript(db, meeting_id)
    return {"indexed_segments": count}
