import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Text, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base

topic_prerequisites = Table(
    "topic_prerequisites",
    Base.metadata,
    Column("topic_id", ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True),
    Column("prerequisite_id", ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True),
)

class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    subject: Mapped["Subject"] = relationship("Subject", back_populates="topics")

    prerequisites: Mapped[list["Topic"]] = relationship(
        "Topic",
        secondary=topic_prerequisites,
        primaryjoin="Topic.id == topic_prerequisites.c.topic_id",
        secondaryjoin="Topic.id == topic_prerequisites.c.prerequisite_id",
        back_populates="dependents"
    )

    dependents: Mapped[list["Topic"]] = relationship(
        "Topic",
        secondary=topic_prerequisites,
        primaryjoin="Topic.id == topic_prerequisites.c.prerequisite_id",
        secondaryjoin="Topic.id == topic_prerequisites.c.topic_id",
        back_populates="prerequisites"
    )