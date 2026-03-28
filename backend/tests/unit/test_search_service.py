"""Tests for the search service logic."""

import pytest

from backend.app.schemas.search import SearchResult


class TestSearchResult:
    def test_search_result_construction(self) -> None:
        result = SearchResult(
            meeting_id=1,
            meeting_title="Team Sync",
            segment_text="We need to prioritize the API work",
            speaker_label="Speaker 1",
            start_time=120.0,
            end_time=128.5,
            relevance_score=0.92,
        )
        assert result.relevance_score == 0.92
        assert result.meeting_id == 1

    def test_search_result_low_relevance(self) -> None:
        result = SearchResult(
            meeting_id=2,
            meeting_title="Random",
            segment_text="Off topic",
            speaker_label="Speaker 3",
            start_time=0.0,
            end_time=1.0,
            relevance_score=0.1,
        )
        assert result.relevance_score < 0.5
