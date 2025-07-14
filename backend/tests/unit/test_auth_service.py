"""
Tests for auth service business logic.
"""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.exceptions import AlreadyExistsException, UnauthorizedException
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.auth import UserRegisterRequest
from app.services.auth_service import AuthService


class TestAuthServiceRegister:
    """Tests for user registration."""

    @pytest.mark.asyncio
    async def test_register_success(self, mock_session, sample_user):
        """Should register a new user successfully."""
        service = AuthService(mock_session)

        # Mock: email doesn't exist
        with patch.object(
            service.user_repo, "email_exists", new_callable=AsyncMock, return_value=False
        ), patch.object(
            service.user_repo, "create", new_callable=AsyncMock, return_value=sample_user
        ):
            data = UserRegisterRequest(
                email="test@example.com",
                password="TestPass123",
                first_name="John",
                last_name="Doe",
                role=UserRole.CANDIDATE,
            )
            result = await service.register(data)

        assert result.email == "test@example.com"
        assert result.first_name == "John"

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, mock_session):
        """Should raise error for duplicate email."""
        service = AuthService(mock_session)

        with patch.object(
            service.user_repo, "email_exists", new_callable=AsyncMock, return_value=True
        ):
            data = UserRegisterRequest(
                email="existing@example.com",
                password="TestPass123",
                first_name="John",
                last_name="Doe",
            )
            with pytest.raises(AlreadyExistsException):
                await service.register(data)


class TestAuthServiceLogin:
    """Tests for user login."""

    @pytest.mark.asyncio
    async def test_login_success(self, mock_session, sample_user):
        """Should login successfully with valid credentials."""
        service = AuthService(mock_session)

        with patch.object(
            service.user_repo, "get_by_email", new_callable=AsyncMock, return_value=sample_user
        ), patch.object(
            service.user_repo, "update_last_login", new_callable=AsyncMock
        ):
            result = await service.login("test@example.com", "TestPass123")

        assert result.access_token
        assert result.refresh_token
        assert result.token_type == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, mock_session, sample_user):
        """Should raise error for wrong password."""
        service = AuthService(mock_session)

        with patch.object(
            service.user_repo, "get_by_email", new_callable=AsyncMock, return_value=sample_user
        ):
            with pytest.raises(UnauthorizedException):
                await service.login("test@example.com", "WrongPassword123")

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, mock_session):
        """Should raise error for nonexistent user."""
        service = AuthService(mock_session)

        with patch.object(
            service.user_repo, "get_by_email", new_callable=AsyncMock, return_value=None
        ):
            with pytest.raises(UnauthorizedException):
                await service.login("nonexistent@example.com", "TestPass123")


class TestAuthServiceRefresh:
    """Tests for token refresh."""

    @pytest.mark.asyncio
    async def test_refresh_with_invalid_token(self, mock_session):
        """Should raise error for invalid refresh token."""
        service = AuthService(mock_session)

        with pytest.raises(UnauthorizedException):
            await service.refresh_tokens("invalid-token")
