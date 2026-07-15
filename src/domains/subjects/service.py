from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.subjects.repository import SubjectRepository
from src.domains.subjects.model import Subject

class SubjectService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = SubjectRepository(session)

    async def create_subject(self, name: str, description: str | None = None) -> Subject:
        subject = await self.repository.create(name=name, description=description)
        await self.session.commit()
        return subject