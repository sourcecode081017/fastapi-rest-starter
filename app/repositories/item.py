"""Data-access layer for items (PostgreSQL SQL CRUD example)."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import Item
from app.schemas.item import ItemCreate, ItemPatch, ItemUpdate


class ItemRepository:
    """Encapsulates all persistence logic for the Item model."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self, owner_id: uuid.UUID, skip: int = 0, limit: int = 100) -> list[Item]:
        result = await self.session.execute(
            select(Item)
            .where(Item.owner_id == owner_id)
            .order_by(Item.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get(self, item_id: uuid.UUID, owner_id: uuid.UUID) -> Item | None:
        result = await self.session.execute(
            select(Item).where(Item.id == item_id, Item.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def create(self, data: ItemCreate, owner_id: uuid.UUID) -> Item:
        item = Item(**data.model_dump(), owner_id=owner_id)
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def replace(self, item: Item, data: ItemUpdate) -> Item:
        for field, value in data.model_dump().items():
            setattr(item, field, value)
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def patch(self, item: Item, data: ItemPatch) -> Item:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def delete(self, item: Item) -> None:
        await self.session.delete(item)
        await self.session.commit()
