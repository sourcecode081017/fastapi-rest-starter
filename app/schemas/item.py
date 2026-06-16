"""Item schemas for the SQL CRUD example resource."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    name: str = Field(min_length=1, max_length=255, examples=["Wireless Mouse"])
    description: str | None = Field(default=None, examples=["Ergonomic 2.4GHz mouse"])
    price: Decimal = Field(default=Decimal("0"), ge=0, examples=[29.99])
    in_stock: bool = True


class ItemCreate(ItemBase):
    """Payload to create an item (POST)."""


class ItemUpdate(BaseModel):
    """Payload for a full replace (PUT) — all fields required except defaults."""

    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    price: Decimal = Field(ge=0)
    in_stock: bool = True


class ItemPatch(BaseModel):
    """Payload for a partial update (PATCH) — every field optional."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=0)
    in_stock: bool | None = None


class ItemRead(ItemBase):
    """Item representation returned to clients."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
