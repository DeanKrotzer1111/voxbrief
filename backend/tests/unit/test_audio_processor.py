"""Tests for audio processing utilities."""

import pytest

from backend.app.services.audio import AudioProcessor, SUPPORTED_FORMATS


class TestAudioProcessor:
    def setup_method(self) -> None:
        self.processor = AudioProcessor()

    def test_validate_supported_wav(self) -> None:
        assert self.processor.validate_file("meeting.wav", "audio/wav") is True

    def test_validate_supported_mp3(self) -> None:
        assert self.processor.validate_file("recording.mp3", "audio/mpeg") is True

    def test_validate_supported_mp4(self) -> None:
        assert self.processor.validate_file("video.mp4", "video/mp4") is True

    def test_validate_supported_m4a(self) -> None:
        assert self.processor.validate_file("audio.m4a", "audio/x-m4a") is True

    def test_validate_supported_ogg(self) -> None:
        assert self.processor.validate_file("file.ogg", "audio/ogg") is True

    def test_validate_supported_flac(self) -> None:
        assert self.processor.validate_file("lossless.flac", "audio/flac") is True

    def test_validate_unsupported_txt(self) -> None:
        assert self.processor.validate_file("notes.txt", "text/plain") is False

    def test_validate_unsupported_pdf(self) -> None:
        assert self.processor.validate_file("doc.pdf", "application/pdf") is False

    def test_validate_no_extension(self) -> None:
        assert self.processor.validate_file("noext", None) is False

    def test_validate_unknown_mime_but_valid_ext(self) -> None:
        # Valid extension should pass even with unknown MIME type
        assert self.processor.validate_file("file.wav", "application/octet-stream") is True

    def test_supported_formats_contains_common(self) -> None:
        assert ".wav" in SUPPORTED_FORMATS
        assert ".mp3" in SUPPORTED_FORMATS
        assert ".mp4" in SUPPORTED_FORMATS
        assert ".flac" in SUPPORTED_FORMATS
