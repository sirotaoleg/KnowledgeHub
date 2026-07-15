import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from src.domains.topics.repository import TopicRepository
from src.domains.topics.model import Topic


class TopicService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TopicRepository(session)

    async def create_topic_with_prerequisites(
            self,
            title: str,
            subject_id: uuid.UUID,
            prerequisite_ids: list[uuid.UUID],
            description: str | None = None
    ) -> Topic:

        topic = await self.repository.create(title=title, subject_id=subject_id, description=description)

        await self.session.flush()

        for prereq_id in prerequisite_ids:
            await self.repository.add_prerequisite(topic_id=topic.id, prerequisite_id=prereq_id)

        await self.session.commit()

        await self.session.refresh(topic, ["prerequisites"])
        return topic

    async def get_learning_path(self, topic_id: uuid.UUID) -> Topic | None:
        return await self.repository.get_with_graph_relations(topic_id)