import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.notes.repository import NoteRepository
from src.domains.notes.model import NoteSuggestion, SuggestionStatus, Note

class NoteService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = NoteRepository(session)

    async def initialize_note(self, topic_id: uuid.UUID, author_id: uuid.UUID, content: str) -> Note | None:
        existing_note = await self.repository.get_note_by_topic(topic_id)
        if existing_note:
            return None

        note = await self.repository.create_note(
            topic_id=topic_id,
            author_id=author_id,
            content=content
        )
        await self.session.commit()
        return note

    async def propose_edit(self, note_id: uuid.UUID, author_id: uuid.UUID, proposed_content: str) -> NoteSuggestion:
        suggestion = await self.repository.create_suggestion(
            note_id=note_id,
            author_id=author_id,
            proposed_content=proposed_content
        )
        await self.session.commit()
        return suggestion

    async def approve_suggestion(self, suggestion_id: uuid.UUID, moderator_id: uuid.UUID) -> bool:
        suggestion = await self.repository.get_suggestion(suggestion_id)
        if not suggestion or suggestion.status != SuggestionStatus.PENDING:
            return False

        note = await self.repository.get_note_by_topic(suggestion.note.topic_id)
        if not note:
            return False

        await self.repository.save_revision(
            note_id=note.id,
            author_id=note.author_id,
            old_content=note.content
        )

        note.content = suggestion.proposed_content
        note.author_id = suggestion.author_id

        suggestion.status = SuggestionStatus.APPROVED
        await self.session.commit()
        return True

    async def reject_suggestion(self, suggestion_id: uuid.UUID, moderator_id: uuid.UUID) -> bool:
        suggestion = await self.repository.get_suggestion(suggestion_id)

        if not suggestion or suggestion.status != SuggestionStatus.PENDING:
            return False

        suggestion.status = SuggestionStatus.REJECTED
        await self.session.commit()
        return True