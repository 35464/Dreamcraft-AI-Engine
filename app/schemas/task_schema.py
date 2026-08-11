"""
DreamCraft AI - Task Schemas (Pydantic)
Validates AI responses for daily task generation.
"""
from typing import Optional
from pydantic import BaseModel, Field


class QuickCheckQuestion(BaseModel):
    """A quick comprehension check question."""
    question: str
    answer: str


class LessonContent(BaseModel):
    """Rich lesson content for a task."""
    introduction: str = ""
    core_explanation: str = ""
    real_world_analogy: str = ""
    step_by_step: list[str] = Field(default_factory=list)
    common_mistakes: list[str] = Field(default_factory=list)
    practice_exercise: str = ""


class TaskItem(BaseModel):
    """Represents a single daily task from AI."""
    title: str
    type: str = Field(..., description="Learn, Practice, Review, Project, Quiz")
    estimated_minutes: int = Field(default=30, ge=5, le=300)
    difficulty: str = Field(default="Beginner")
    lesson: Optional[LessonContent] = None
    key_takeaways: list[str] = Field(default_factory=list)
    quick_check: list[QuickCheckQuestion] = Field(default_factory=list)


class TaskListResponse(BaseModel):
    """Validates Gemini's daily task list response."""
    tasks: list[TaskItem]
