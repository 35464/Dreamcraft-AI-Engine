"""
DreamCraft AI - AI Recommendation Model
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AIRecommendation(Base):
    """Stores AI-generated duration and strategy recommendations."""

    __tablename__ = "ai_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    recommendation_type: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=True)
    suggested_duration_days: Mapped[int] = mapped_column(Integer, nullable=True)
    content_json: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relationships
    goal: Mapped["Goal"] = relationship("Goal", back_populates="recommendations")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return (
            f"<AIRecommendation id={self.id} goal_id={self.goal_id} "
            f"type='{self.recommendation_type}'>"
        )
