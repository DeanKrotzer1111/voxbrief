"""Audio processing utilities for file validation and conversion."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = {".wav", ".mp3", ".mp4", ".m4a", ".ogg", ".flac", ".webm", ".wma"}
SUPPORTED_MIME_TYPES = {
    "audio/wav",
    "audio/mpeg",
    "audio/mp4",
    "audio/x-m4a",
    "audio/ogg",
    "audio/flac",
    "audio/webm",
    "video/mp4",
    "video/webm",
}


class AudioProcessor:
    """Handles audio file validation, conversion, and metadata extraction."""

    def validate_file(self, filename: str, content_type: str | None) -> bool:
        """Check if the uploaded file is a supported audio format."""
        ext = Path(filename).suffix.lower()
        if ext not in SUPPORTED_FORMATS:
            return False
        if content_type and content_type not in SUPPORTED_MIME_TYPES:
            # Allow unknown MIME types if extension is valid
            logger.warning("Unexpected MIME type %s for file %s", content_type, filename)
        return True

    def get_duration(self, file_path: Path) -> float | None:
        """Get audio duration in seconds using ffprobe."""
        try:
            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "quiet",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
        except (subprocess.TimeoutExpired, ValueError, FileNotFoundError):
            logger.warning("ffprobe failed for %s", file_path)
        return None

    def convert_to_wav(self, input_path: Path, output_path: Path | None = None) -> Path:
        """Convert audio to WAV format (16kHz mono) for optimal Whisper processing."""
        if output_path is None:
            output_path = input_path.with_suffix(".wav")

        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-i", str(input_path),
                    "-ar", "16000",
                    "-ac", "1",
                    "-c:a", "pcm_s16le",
                    "-y",
                    str(output_path),
                ],
                capture_output=True,
                check=True,
                timeout=300,
            )
            return output_path
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logger.error("Audio conversion failed: %s", e)
            raise RuntimeError(f"Audio conversion failed: {e}") from e

    def get_metadata(self, file_path: Path) -> dict[str, Any]:
        """Extract audio metadata using ffprobe."""
        try:
            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "quiet",
                    "-print_format", "json",
                    "-show_format",
                    "-show_streams",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                import json
                return json.loads(result.stdout)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        return {}


audio_processor = AudioProcessor()
