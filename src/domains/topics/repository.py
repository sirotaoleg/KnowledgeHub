import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from src.domains.topics.model import Topic, topic_prerequisites

class TopicRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, title: str, subject_id: uuid.UUID, description: str | None = None) -> Topic:
        topic = Topic(title=title, subject_id=subject_id, description=description)
        self.session.add(topic)
        return topic

    async def get_by_id(self, topic_id: uuid.UUID) -> Topic | None:
        result = await self.session.execute(select(Topic).where(Topic.id == topic_id))
        return result.scalar_one_or_none()

    async def get_with_graph_relations(self, topic_id: uuid.UUID) -> Topic | None:
        query = (
            select(Topic)
            .where(Topic.id == topic_id)
            .options(
                selectinload(Topic.prerequisites),
                selectinload(Topic.dependents)
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def add_prerequisite(self, topic_id: uuid.UUID, prerequisite_id: uuid.UUID) -> None:
        stmt = topic_prerequisites.insert().values(
            topic_id=topic_id,
            prerequisite_id=prerequisite_id
        )
        await self.session.execute(stmt)