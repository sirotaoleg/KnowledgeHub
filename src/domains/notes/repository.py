import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.notes.model import Note, NoteRevision, NoteSuggestion, SuggestionStatus

class NoteRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_note(self, topic_id: uuid.UUID, author_id: uuid.UUID, content: str) -> Note:
        note = Note(topic_id=topic_id, author_id=author_id, content=content)
        self.session.add(note)
        return note

    async def get_note_by_topic(self, topic_id: uuid.UUID) -> Note | None:
        result = await self.session.execute(select(Note).where(Note.topic_id == topic_id))
        return result.scalar_one_or_none()

    async def create_suggestion(self, note_id: uuid.UUID, author_id: uuid.UUID, proposed_content: str) -> NoteSuggestion:
        suggestion = NoteSuggestion(note_id=note_id, author_id=author_id, proposed_content=proposed_content)
        self.session.add(suggestion)
        return suggestion

    async def get_suggestion(self, suggestion_id: uuid.UUID) -> NoteSuggestion | None:
        result = await self.session.execute(select(NoteSuggestion).where(NoteSuggestion.id == suggestion_id))
        return result.scalar_one_or_none()

    async def save_revision(self, note_id: uuid.UUID, author_id: uuid.UUID, old_content: str) -> NoteRevision:
        revision = NoteRevision(note_id=note_id, author_id=author_id, content_snapshot=old_content)
        self.session.add(revision)
        return revision

    async def get_revision_history(self, note_id: uuid.UUID) -> Sequence[NoteRevision]:
        query = select(NoteRevision).where(NoteRevision.note_id == note_id).order_by(NoteRevision.created_at.desc())
        result = await self.session.execute(query)
        return result.scalars().all()