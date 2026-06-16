"""Data-access layer for notes (MongoDB NoSQL CRUD example)."""

from datetime import UTC, datetime

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.schemas.note import NoteCreate, NotePatch, NoteUpdate

COLLECTION = "notes"


def _to_read_dict(doc: dict) -> dict:
    """Map a raw Mongo document into a NoteRead-compatible dict."""
    doc = dict(doc)
    doc["id"] = str(doc.pop("_id"))
    return doc


class NoteRepository:
    """Encapsulates all persistence logic for notes stored in MongoDB."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.collection = db[COLLECTION]

    @staticmethod
    def _oid(note_id: str) -> ObjectId | None:
        try:
            return ObjectId(note_id)
        except (InvalidId, TypeError):
            return None

    async def list(self, owner_id: str, skip: int = 0, limit: int = 100) -> list[dict]:
        cursor = (
            self.collection.find({"owner_id": owner_id})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        return [_to_read_dict(doc) async for doc in cursor]

    async def get(self, note_id: str, owner_id: str) -> dict | None:
        oid = self._oid(note_id)
        if oid is None:
            return None
        doc = await self.collection.find_one({"_id": oid, "owner_id": owner_id})
        return _to_read_dict(doc) if doc else None

    async def create(self, data: NoteCreate, owner_id: str) -> dict:
        now = datetime.now(UTC)
        doc = {
            **data.model_dump(),
            "owner_id": owner_id,
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return _to_read_dict(doc)

    async def replace(self, note_id: str, owner_id: str, data: NoteUpdate) -> dict | None:
        oid = self._oid(note_id)
        if oid is None:
            return None
        updated = {**data.model_dump(), "updated_at": datetime.now(UTC)}
        doc = await self.collection.find_one_and_update(
            {"_id": oid, "owner_id": owner_id},
            {"$set": updated},
            return_document=True,
        )
        return _to_read_dict(doc) if doc else None

    async def patch(self, note_id: str, owner_id: str, data: NotePatch) -> dict | None:
        oid = self._oid(note_id)
        if oid is None:
            return None
        changes = data.model_dump(exclude_unset=True)
        if changes:
            changes["updated_at"] = datetime.now(UTC)
        doc = await self.collection.find_one_and_update(
            {"_id": oid, "owner_id": owner_id},
            {"$set": changes},
            return_document=True,
        )
        return _to_read_dict(doc) if doc else None

    async def delete(self, note_id: str, owner_id: str) -> bool:
        oid = self._oid(note_id)
        if oid is None:
            return False
        result = await self.collection.delete_one({"_id": oid, "owner_id": owner_id})
        return result.deleted_count == 1
