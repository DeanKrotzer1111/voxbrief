"""Tests for security utilities: password hashing and JWT tokens."""

import pytest
from jose import JWTError

from backend.app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


class TestPasswordHashing:
    def test_hash_password_returns_string(self) -> None:
        hashed = hash_password("mypassword")
        assert isinstance(hashed, str)
        assert hashed != "mypassword"

    def test_hash_password_different_each_time(self) -> None:
        h1 = hash_password("same")
        h2 = hash_password("same")
        assert h1 != h2  # bcrypt uses random salt

    def test_verify_password_correct(self) -> None:
        hashed = hash_password("correctpassword")
        assert verify_password("correctpassword", hashed) is True

    def test_verify_password_incorrect(self) -> None:
        hashed = hash_password("correctpassword")
        assert verify_password("wrongpassword", hashed) is False

    def test_verify_password_empty_string(self) -> None:
        hashed = hash_password("")
        assert verify_password("", hashed) is True
        assert verify_password("notempty", hashed) is False


class TestJWTTokens:
    def test_create_and_decode_token(self) -> None:
        token = create_access_token("42")
        payload = decode_access_token(token)
        assert payload["sub"] == "42"
        assert "exp" in payload

    def test_token_with_extra_claims(self) -> None:
        token = create_access_token("1", extra_claims={"role": "admin"})
        payload = decode_access_token(token)
        assert payload["sub"] == "1"
        assert payload["role"] == "admin"

    def test_token_with_integer_subject(self) -> None:
        token = create_access_token(99)
        payload = decode_access_token(token)
        assert payload["sub"] == "99"

    def test_decode_invalid_token_raises(self) -> None:
        with pytest.raises(JWTError):
            decode_access_token("invalid.token.here")

    def test_decode_tampered_token_raises(self) -> None:
        token = create_access_token("1")
        tampered = token[:-5] + "XXXXX"
        with pytest.raises(JWTError):
            decode_access_token(tampered)
