"""SQL CRUD example: Items stored in PostgreSQL.

Demonstrates GET (list + single), POST, PUT (full replace),
PATCH (partial update) and DELETE — all scoped to the authenticated user.
"""

import uuid

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser, DBSession
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemPatch, ItemRead, ItemUpdate

router = APIRouter(prefix="/items", tags=["items (SQL / PostgreSQL)"])


@router.get("", response_model=list[ItemRead], summary="List items")
async def list_items(
    session: DBSession,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
) -> list[ItemRead]:
    items = await ItemRepository(session).list(current_user.id, skip=skip, limit=limit)
    return [ItemRead.model_validate(item) for item in items]


@router.post(
    "",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create an item",
)
async def create_item(
    payload: ItemCreate, session: DBSession, current_user: CurrentUser
) -> ItemRead:
    item = await ItemRepository(session).create(payload, owner_id=current_user.id)
    return ItemRead.model_validate(item)


@router.get("/{item_id}", response_model=ItemRead, summary="Get an item")
async def get_item(
    item_id: uuid.UUID, session: DBSession, current_user: CurrentUser
) -> ItemRead:
    item = await ItemRepository(session).get(item_id, owner_id=current_user.id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemRead.model_validate(item)


@router.put("/{item_id}", response_model=ItemRead, summary="Replace an item")
async def replace_item(
    item_id: uuid.UUID,
    payload: ItemUpdate,
    session: DBSession,
    current_user: CurrentUser,
) -> ItemRead:
    repo = ItemRepository(session)
    item = await repo.get(item_id, owner_id=current_user.id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    item = await repo.replace(item, payload)
    return ItemRead.model_validate(item)


@router.patch("/{item_id}", response_model=ItemRead, summary="Partially update an item")
async def patch_item(
    item_id: uuid.UUID,
    payload: ItemPatch,
    session: DBSession,
    current_user: CurrentUser,
) -> ItemRead:
    repo = ItemRepository(session)
    item = await repo.get(item_id, owner_id=current_user.id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    item = await repo.patch(item, payload)
    return ItemRead.model_validate(item)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an item",
)
async def delete_item(
    item_id: uuid.UUID, session: DBSession, current_user: CurrentUser
) -> None:
    repo = ItemRepository(session)
    item = await repo.get(item_id, owner_id=current_user.id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    await repo.delete(item)
