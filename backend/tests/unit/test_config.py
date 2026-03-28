"""Tests for application configuration."""

from pathlib import Path

from backend.app.core.config import Settings


class TestSettings:
    def test_default_values(self) -> None:
        s = Settings(
            database_url="sqlite+aiosqlite:///:memory:",
            database_url_sync="sqlite:///:memory:",
        )
        assert s.app_name == "VoxBrief"
        assert s.api_port == 8000
        assert s.jwt_algorithm == "HS256"
        assert s.max_upload_size_mb == 500

    def test_max_upload_bytes(self) -> None:
        s = Settings(
            max_upload_size_mb=100,
            database_url="sqlite+aiosqlite:///:memory:",
            database_url_sync="sqlite:///:memory:",
        )
        assert s.max_upload_bytes == 100 * 1024 * 1024

    def test_upload_path_creates_directory(self, tmp_path: Path) -> None:
        s = Settings(
            upload_dir=str(tmp_path / "test_uploads"),
            database_url="sqlite+aiosqlite:///:memory:",
            database_url_sync="sqlite:///:memory:",
        )
        path = s.upload_path
        assert path.exists()
        assert path.is_dir()
