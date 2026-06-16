"""NoSQL CRUD example: Notes stored in MongoDB.

Demonstrates GET (list + single), POST, PUT (full replace),
PATCH (partial update) and DELETE — all scoped to the authenticated user.
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser, MongoDB
from app.repositories.note import NoteRepository
from app.schemas.note import NoteCreate, NotePatch, NoteRead, NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes (NoSQL / MongoDB)"])


@router.get("", response_model=list[NoteRead], summary="List notes")
async def list_notes(
    db: MongoDB,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
) -> list[NoteRead]:
    notes = await NoteRepository(db).list(str(current_user.id), skip=skip, limit=limit)
    return [NoteRead.model_validate(note) for note in notes]


@router.post(
    "",
    response_model=NoteRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a note",
)
async def create_note(
    payload: NoteCreate, db: MongoDB, current_user: CurrentUser
) -> NoteRead:
    note = await NoteRepository(db).create(payload, owner_id=str(current_user.id))
    return NoteRead.model_validate(note)


@router.get("/{note_id}", response_model=NoteRead, summary="Get a note")
async def get_note(note_id: str, db: MongoDB, current_user: CurrentUser) -> NoteRead:
    note = await NoteRepository(db).get(note_id, owner_id=str(current_user.id))
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return NoteRead.model_validate(note)


@router.put("/{note_id}", response_model=NoteRead, summary="Replace a note")
async def replace_note(
    note_id: str, payload: NoteUpdate, db: MongoDB, current_user: CurrentUser
) -> NoteRead:
    note = await NoteRepository(db).replace(note_id, str(current_user.id), payload)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return NoteRead.model_validate(note)


@router.patch("/{note_id}", response_model=NoteRead, summary="Partially update a note")
async def patch_note(
    note_id: str, payload: NotePatch, db: MongoDB, current_user: CurrentUser
) -> NoteRead:
    note = await NoteRepository(db).patch(note_id, str(current_user.id), payload)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return NoteRead.model_validate(note)


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a note",
)
async def delete_note(note_id: str, db: MongoDB, current_user: CurrentUser) -> None:
    deleted = await NoteRepository(db).delete(note_id, owner_id=str(current_user.id))
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
