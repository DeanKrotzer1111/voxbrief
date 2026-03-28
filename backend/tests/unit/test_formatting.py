"""Tests for text formatting utilities."""

from backend.app.utils.formatting import (
    clean_transcript_text,
    format_duration,
    format_timestamp,
    truncate,
)


class TestFormatDuration:
    def test_seconds_only(self) -> None:
        assert format_duration(45) == "45s"

    def test_minutes_and_seconds(self) -> None:
        assert format_duration(125) == "2m 5s"

    def test_hours_minutes_seconds(self) -> None:
        assert format_duration(3661) == "1h 1m 1s"

    def test_zero(self) -> None:
        assert format_duration(0) == "0s"

    def test_float_input(self) -> None:
        assert format_duration(90.7) == "1m 30s"


class TestFormatTimestamp:
    def test_short_timestamp(self) -> None:
        assert format_timestamp(65) == "01:05"

    def test_hour_timestamp(self) -> None:
        assert format_timestamp(3661) == "01:01:01"

    def test_zero(self) -> None:
        assert format_timestamp(0) == "00:00"


class TestTruncate:
    def test_short_text_unchanged(self) -> None:
        assert truncate("hello", max_length=10) == "hello"

    def test_long_text_truncated(self) -> None:
        result = truncate("a" * 300, max_length=200)
        assert len(result) == 200
        assert result.endswith("...")

    def test_custom_suffix(self) -> None:
        result = truncate("a" * 20, max_length=10, suffix="~~")
        assert result.endswith("~~")
        assert len(result) == 10

    def test_exact_length(self) -> None:
        text = "a" * 200
        assert truncate(text, max_length=200) == text


class TestCleanTranscriptText:
    def test_extra_whitespace(self) -> None:
        assert clean_transcript_text("  hello   world  ") == "hello world"

    def test_smart_quotes(self) -> None:
        result = clean_transcript_text("\u201cHello\u201d he said")
        assert result == '"Hello" he said'

    def test_newlines(self) -> None:
        assert clean_transcript_text("line1\n\nline2") == "line1 line2"

    def test_already_clean(self) -> None:
        assert clean_transcript_text("already clean") == "already clean"
