"""
DreamCraft AI - Test Schemas (Pydantic)
Validates AI responses for weekly test generation and grading.
"""
from typing import Optional
from pydantic import BaseModel, Field


class TestQuestion(BaseModel):
    """A single test question."""
    type: str = Field(..., description="mcq, true_false, fill_blank, short_answer, scenario")
    question: str
    options: Optional[list[str]] = None  # For MCQ questions
    correct_answer: str
    explanation: str = ""
    topic: str = ""


class TestQuestionsResponse(BaseModel):
    """Validates Gemini's weekly test generation response."""
    questions: list[TestQuestion]


class GradingResponse(BaseModel):
    """Validates Gemini's short-answer grading response."""
    score: float = Field(..., ge=0)
    max_score: float = Field(..., ge=1)
    feedback: str
    corrected_answer: str = ""
    weak_areas: list[str] = Field(default_factory=list)
