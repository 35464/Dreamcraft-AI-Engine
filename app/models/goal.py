"""
DreamCraft AI - Goal Model
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Goal(Base):
    """Represents a user's goal."""

    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    daily_hours: Mapped[float] = mapped_column(Integer, nullable=False)
    skill_level: Mapped[str] = mapped_column(String(50), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(50), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="goals")  # type: ignore[name-defined]
    roadmaps: Mapped[list] = relationship("Roadmap", back_populates="goal", lazy="select")
    tasks: Mapped[list] = relationship("Task", back_populates="goal", lazy="select")
    weekly_tests: Mapped[list] = relationship("WeeklyTest", back_populates="goal", lazy="select")
    recommendations: Mapped[list] = relationship(
        "AIRecommendation", back_populates="goal", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Goal id={self.id} title='{self.title}' status='{self.status}'>"
