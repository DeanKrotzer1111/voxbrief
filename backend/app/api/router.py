"""Central API router that aggregates all endpoint routers."""

from fastapi import APIRouter

from backend.app.api.endpoints import (
    actions,
    auth,
    meetings,
    search,
    speakers,
    teams,
    transcripts,
)

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(meetings.router, prefix="/meetings", tags=["Meetings"])
api_router.include_router(transcripts.router, prefix="/transcripts", tags=["Transcripts"])
api_router.include_router(actions.router, prefix="/actions", tags=["Action Items"])
api_router.include_router(search.router, prefix="/search", tags=["Search"])
api_router.include_router(speakers.router, prefix="/speakers", tags=["Speakers"])
api_router.include_router(teams.router, prefix="/teams", tags=["Teams"])
