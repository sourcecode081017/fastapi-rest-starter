"""Note schemas for the NoSQL (MongoDB) CRUD example resource."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NoteBase(BaseModel):
    title: str = Field(min_length=1, max_length=255, examples=["Shopping list"])
    content: str = Field(default="", examples=["Milk, eggs, bread"])
    tags: list[str] = Field(default_factory=list, examples=[["personal", "todo"]])


class NoteCreate(NoteBase):
    """Payload to create a note (POST)."""


class NoteUpdate(NoteBase):
    """Payload for a full replace (PUT)."""


class NotePatch(BaseModel):
    """Payload for a partial update (PATCH) — every field optional."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = None
    tags: list[str] | None = None


class NoteRead(NoteBase):
    """Note representation returned to clients."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    owner_id: str
    created_at: datetime
    updated_at: datetime
