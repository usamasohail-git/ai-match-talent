"""
Tests for the security module (JWT tokens and password hashing).
"""

from datetime import timedelta

import pytest
from jose import JWTError

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)


class TestPasswordHashing:
    """Tests for password hashing functions."""

    def test_hash_password_returns_hash(self):
        """Hash should not equal plain password."""
        password = "MySecurePass123"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) > 0

    def test_verify_correct_password(self):
        """Verification should pass for correct password."""
        password = "MySecurePass123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        """Verification should fail for wrong password."""
        hashed = hash_password("CorrectPassword123")
        assert verify_password("WrongPassword123", hashed) is False

    def test_different_hashes_for_same_password(self):
        """Same password should produce different hashes (salt)."""
        password = "MySecurePass123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2


class TestAccessTokens:
    """Tests for JWT access token operations."""

    def test_create_access_token(self):
        """Should create a valid JWT access token."""
        token = create_access_token("user-123")
        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_access_token(self):
        """Should decode a valid access token."""
        user_id = "user-123"
        token = create_access_token(user_id, extra_claims={"role": "candidate"})
        payload = decode_access_token(token)
        assert payload["sub"] == user_id
        assert payload["role"] == "candidate"
        assert payload["type"] == "access"

    def test_access_token_with_custom_expiry(self):
        """Should accept custom expiration."""
        token = create_access_token("user-123", expires_delta=timedelta(hours=2))
        payload = decode_access_token(token)
        assert payload["sub"] == "user-123"

    def test_decode_expired_access_token(self):
        """Should raise error for expired token."""
        token = create_access_token(
            "user-123", expires_delta=timedelta(seconds=-1)
        )
        with pytest.raises(JWTError):
            decode_access_token(token)

    def test_decode_invalid_access_token(self):
        """Should raise error for invalid token."""
        with pytest.raises(JWTError):
            decode_access_token("invalid.token.here")


class TestRefreshTokens:
    """Tests for JWT refresh token operations."""

    def test_create_refresh_token(self):
        """Should create a valid JWT refresh token."""
        token = create_refresh_token("user-123")
        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_refresh_token(self):
        """Should decode a valid refresh token."""
        user_id = "user-456"
        token = create_refresh_token(user_id)
        payload = decode_refresh_token(token)
        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"

    def test_access_token_cannot_be_used_as_refresh(self):
        """Access token should not be decodable as refresh token."""
        token = create_access_token("user-123")
        with pytest.raises(JWTError):
            decode_refresh_token(token)

    def test_refresh_token_cannot_be_used_as_access(self):
        """Refresh token should not be decodable as access token."""
        token = create_refresh_token("user-123")
        with pytest.raises(JWTError):
            decode_access_token(token)
