"""
DreamCraft AI - Task Model
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Task(Base):
    """Represents a daily learning task."""

    __tablename__ = "daily_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)  # Learn, Practice, etc.
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    difficulty: Mapped[str] = mapped_column(String(50), nullable=False, default="Beginner")
    content_json: Mapped[str] = mapped_column(Text, nullable=True)  # Full lesson JSON
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # Relationships
    goal: Mapped["Goal"] = relationship("Goal", back_populates="tasks")  # type: ignore[name-defined]
    completions: Mapped[list] = relationship(
        "TaskCompletion", back_populates="task", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Task id={self.id} title='{self.title}' status='{self.status}'>"


class TaskCompletion(Base):
    """Records when a task was completed."""

    __tablename__ = "task_completions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    task_id: Mapped[int] = mapped_column(Integer, ForeignKey("daily_tasks.id"), nullable=False, index=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False, index=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    time_spent_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="completions")

    def __repr__(self) -> str:
        return f"<TaskCompletion id={self.id} task_id={self.task_id}>"
