"""
DreamCraft AI - Roadmap Model
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Roadmap(Base):
    """Represents an AI-generated roadmap for a goal."""

    __tablename__ = "roadmaps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    content_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relationships
    goal: Mapped["Goal"] = relationship("Goal", back_populates="roadmaps")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<Roadmap id={self.id} goal_id={self.goal_id}>"
