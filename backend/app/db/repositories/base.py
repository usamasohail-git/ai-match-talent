"""
Base repository with generic CRUD operations.

Implements the Repository pattern with async SQLAlchemy support.
All domain-specific repositories should inherit from BaseRepository.
"""

import uuid
from typing import Any, Generic, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic async repository with CRUD operations.

    Provides a consistent data access layer for all models.
    """

    def __init__(self, model: type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, id: uuid.UUID) -> ModelType | None:
        """Get a single record by ID."""
        result = await self.session.get(self.model, id)
        return result

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        order_by: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> list[ModelType]:
        """Get all records with pagination and optional filtering."""
        query = select(self.model)

        if filters:
            query = self._apply_filters(query, filters)

        if order_by:
            column = getattr(self.model, order_by.lstrip("-"), None)
            if column is not None:
                if order_by.startswith("-"):
                    query = query.order_by(column.desc())
                else:
                    query = query.order_by(column.asc())

        query = query.offset(offset).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count(self, filters: dict[str, Any] | None = None) -> int:
        """Count records with optional filtering."""
        query = select(func.count()).select_from(self.model)
        if filters:
            query = self._apply_filters(query, filters)
        result = await self.session.execute(query)
        return result.scalar_one()

    async def create(self, obj_data: dict[str, Any]) -> ModelType:
        """Create a new record."""
        instance = self.model(**obj_data)
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def update(
        self, id: uuid.UUID, obj_data: dict[str, Any]
    ) -> ModelType | None:
        """Update a record by ID."""
        instance = await self.get_by_id(id)
        if instance is None:
            return None

        for key, value in obj_data.items():
            if value is not None and hasattr(instance, key):
                setattr(instance, key, value)

        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def delete(self, id: uuid.UUID) -> bool:
        """Delete a record by ID."""
        instance = await self.get_by_id(id)
        if instance is None:
            return False

        await self.session.delete(instance)
        await self.session.flush()
        return True

    def _apply_filters(
        self, query: Select, filters: dict[str, Any]
    ) -> Select:
        """Apply simple equality filters to a query."""
        for key, value in filters.items():
            column = getattr(self.model, key, None)
            if column is not None and value is not None:
                query = query.where(column == value)
        return query
