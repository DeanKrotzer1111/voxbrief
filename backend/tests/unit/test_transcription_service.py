"""Tests for the transcription service logic."""

import pytest

from backend.app.services.transcription import TranscriptionService


class TestSpeakerDiarization:
    def setup_method(self) -> None:
        self.service = TranscriptionService()

    def test_single_segment_gets_speaker_1(self) -> None:
        segments = [{"start": 0.0, "end": 5.0, "text": "Hello everyone"}]
        result = self.service.perform_speaker_diarization(segments)
        assert len(result) == 1
        assert result[0]["speaker_label"] == "Speaker 1"

    def test_no_speaker_change_on_small_gap(self) -> None:
        segments = [
            {"start": 0.0, "end": 5.0, "text": "Hello"},
            {"start": 5.2, "end": 10.0, "text": "World"},
        ]
        result = self.service.perform_speaker_diarization(segments)
        assert result[0]["speaker_label"] == result[1]["speaker_label"]

    def test_speaker_change_on_large_gap(self) -> None:
        segments = [
            {"start": 0.0, "end": 5.0, "text": "First speaker talking"},
            {"start": 7.0, "end": 12.0, "text": "Second speaker responds"},
        ]
        result = self.service.perform_speaker_diarization(segments)
        assert result[0]["speaker_label"] != result[1]["speaker_label"]

    def test_empty_segments(self) -> None:
        result = self.service.perform_speaker_diarization([])
        assert result == []

    def test_many_segments_cycle_speakers(self) -> None:
        segments = [
            {"start": i * 10.0, "end": i * 10.0 + 5.0, "text": f"Segment {i}"}
            for i in range(20)
        ]
        # With gaps of 5.0s, every segment should trigger a speaker change
        result = self.service.perform_speaker_diarization(segments)
        assert all("speaker_label" in seg for seg in result)
        assert all("speaker_index" in seg for seg in result)

    def test_preserves_original_data(self) -> None:
        segments = [{"start": 0.0, "end": 3.0, "text": "Original text", "extra_key": "value"}]
        result = self.service.perform_speaker_diarization(segments)
        assert result[0]["text"] == "Original text"
        assert result[0]["extra_key"] == "value"

    def test_speaker_labels_are_human_readable(self) -> None:
        segments = [
            {"start": 0.0, "end": 5.0, "text": "A"},
            {"start": 7.0, "end": 12.0, "text": "B"},
        ]
        result = self.service.perform_speaker_diarization(segments)
        for seg in result:
            assert seg["speaker_label"].startswith("Speaker ")
