import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.subjects.model import Subject

class SubjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, name: str, description: str | None = None) -> Subject:
        subject = Subject(name=name, description=description)
        self.session.add(subject)
        return subject

    async def get_all(self) -> Sequence[Subject]:
        result = await self.session.execute(select(Subject).order_by(Subject.name))
        return result.scalars().all()