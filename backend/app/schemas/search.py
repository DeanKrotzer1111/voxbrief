"""Search schemas."""

from pydantic import BaseModel


class SearchQuery(BaseModel):
    query: str
    meeting_id: int | None = None
    limit: int = 10


class SearchResult(BaseModel):
    meeting_id: int
    meeting_title: str
    segment_text: str
    speaker_label: str
    start_time: float
    end_time: float
    relevance_score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    total: int
