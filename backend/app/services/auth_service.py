"""
Authentication service.

Handles user registration, login, token refresh, and password management.
Implements business logic between API layer and data layer.
"""

import uuid
from datetime import datetime, timezone

import structlog
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import (
    AlreadyExistsException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.db.repositories.user_repository import UserRepository
from app.models.user import User, UserRole
from app.schemas.auth import (
    ChangePasswordRequest,
    TokenResponse,
    UserRegisterRequest,
    UserResponse,
    UserUpdateRequest,
)

logger = structlog.get_logger(__name__)
settings = get_settings()


class AuthService:
    """Service layer for authentication operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)

    async def register(self, data: UserRegisterRequest) -> UserResponse:
        """Register a new user.

        Args:
            data: Registration request data.

        Returns:
            Created user response.

        Raises:
            AlreadyExistsException: If email is already registered.
        """
        # Check if email exists
        if await self.user_repo.email_exists(data.email):
            raise AlreadyExistsException("User", "email", data.email)

        # Create user
        user_data = {
            "email": data.email,
            "hashed_password": hash_password(data.password),
            "first_name": data.first_name,
            "last_name": data.last_name,
            "role": data.role,
            "is_active": True,
            "is_verified": False,
        }
        user = await self.user_repo.create(user_data)

        logger.info(
            "user_registered",
            user_id=str(user.id),
            email=user.email,
            role=user.role.value,
        )

        return UserResponse.model_validate(user)

    async def login(self, email: str, password: str) -> TokenResponse:
        """Authenticate user and return tokens.

        Args:
            email: User email.
            password: Plain text password.

        Returns:
            JWT token response.

        Raises:
            UnauthorizedException: If credentials are invalid.
        """
        user = await self.user_repo.get_by_email(email)

        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password")

        if not user.is_active:
            raise ForbiddenException("Account is deactivated")

        # Update last login
        await self.user_repo.update_last_login(user.id)

        # Generate tokens
        extra_claims = {"role": user.role.value}
        access_token = create_access_token(str(user.id), extra_claims=extra_claims)
        refresh_token = create_refresh_token(str(user.id))

        logger.info("user_logged_in", user_id=str(user.id))

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def refresh_tokens(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token.

        Args:
            refresh_token: Valid refresh token.

        Returns:
            New JWT token response.

        Raises:
            UnauthorizedException: If refresh token is invalid.
        """
        try:
            payload = decode_refresh_token(refresh_token)
            user_id = payload.get("sub")
            if user_id is None:
                raise UnauthorizedException("Invalid refresh token")
        except JWTError:
            raise UnauthorizedException("Invalid or expired refresh token")

        user = await self.user_repo.get_active_by_id(uuid.UUID(user_id))
        if user is None:
            raise UnauthorizedException("User not found or inactive")

        # Generate new tokens
        extra_claims = {"role": user.role.value}
        new_access_token = create_access_token(str(user.id), extra_claims=extra_claims)
        new_refresh_token = create_refresh_token(str(user.id))

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def get_current_user(self, user_id: uuid.UUID) -> UserResponse:
        """Get current authenticated user profile.

        Args:
            user_id: UUID of the authenticated user.

        Returns:
            User response.

        Raises:
            NotFoundException: If user not found.
        """
        user = await self.user_repo.get_active_by_id(user_id)
        if user is None:
            raise NotFoundException("User", str(user_id))
        return UserResponse.model_validate(user)

    async def update_user(
        self, user_id: uuid.UUID, data: UserUpdateRequest
    ) -> UserResponse:
        """Update user profile.

        Args:
            user_id: UUID of the user to update.
            data: Update request data.

        Returns:
            Updated user response.

        Raises:
            NotFoundException: If user not found.
        """
        update_data = data.model_dump(exclude_unset=True)
        user = await self.user_repo.update(user_id, update_data)
        if user is None:
            raise NotFoundException("User", str(user_id))
        return UserResponse.model_validate(user)

    async def change_password(
        self, user_id: uuid.UUID, data: ChangePasswordRequest
    ) -> None:
        """Change user password.

        Args:
            user_id: UUID of the user.
            data: Password change request.

        Raises:
            NotFoundException: If user not found.
            UnauthorizedException: If current password is wrong.
        """
        user = await self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundException("User", str(user_id))

        if not verify_password(data.current_password, user.hashed_password):
            raise UnauthorizedException("Current password is incorrect")

        user.hashed_password = hash_password(data.new_password)
        await self.session.flush()

        logger.info("password_changed", user_id=str(user_id))
