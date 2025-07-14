"""
Pytest configuration and shared fixtures.
"""

import asyncio
import uuid
from collections.abc import AsyncGenerator
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio

from app.config import Settings
from app.core.security import hash_password
from app.models.user import User, UserRole


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def settings():
    """Override settings for testing."""
    return Settings(
        DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/ai_talent_match_test",
        ENVIRONMENT="local",
        DEBUG=True,
        JWT_SECRET="test-jwt-secret-key",
        REFRESH_SECRET="test-refresh-secret-key",
        REDIS_URL="redis://localhost:6379/15",
    )


@pytest.fixture
def mock_session():
    """Create a mock async database session."""
    session = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    session.execute = AsyncMock()
    session.get = AsyncMock()
    session.add = MagicMock()
    session.delete = AsyncMock()
    return session


@pytest.fixture
def sample_user() -> User:
    """Create a sample user for testing."""
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        hashed_password=hash_password("TestPass123"),
        first_name="John",
        last_name="Doe",
        role=UserRole.CANDIDATE,
        is_active=True,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    return user


@pytest.fixture
def sample_recruiter() -> User:
    """Create a sample recruiter for testing."""
    user = User(
        id=uuid.uuid4(),
        email="recruiter@example.com",
        hashed_password=hash_password("TestPass123"),
        first_name="Jane",
        last_name="Smith",
        role=UserRole.RECRUITER,
        is_active=True,
        is_verified=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    return user


@pytest.fixture
def sample_admin() -> User:
    """Create a sample admin for testing."""
    user = User(
        id=uuid.uuid4(),
        email="admin@example.com",
        hashed_password=hash_password("AdminPass123"),
        first_name="Admin",
        last_name="User",
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    return user
