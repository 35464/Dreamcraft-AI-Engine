"""
DreamCraft AI - Goal Schemas (Pydantic)
Validates AI responses for goal refinement and roadmap generation.
"""
from typing import Optional
from pydantic import BaseModel, Field


class GoalRefinementResponse(BaseModel):
    """Validates Gemini's refined goal JSON response."""
    refined_title: str = Field(..., description="Refined, clear goal title")
    refined_description: str = Field(..., description="Detailed goal description")
    category: str = Field(..., description="Goal category")
    difficulty: str = Field(..., description="Estimated difficulty level")
    realistic: bool = Field(..., description="Whether the goal is realistic")
    notes: str = Field(default="", description="Additional notes from AI")


class WeekBreakdown(BaseModel):
    """Represents a single week in a roadmap phase."""
    week_number: int
    topics: list[str]
    milestone: str


class RoadmapPhase(BaseModel):
    """Represents a phase in the learning roadmap."""
    phase_number: int
    title: str
    description: str
    weeks: list[WeekBreakdown]


class RoadmapResponse(BaseModel):
    """Validates Gemini's roadmap JSON response."""
    phases: list[RoadmapPhase]


class GoalInput(BaseModel):
    """Validates user input when creating a goal."""
    title: str = Field(..., min_length=3, max_length=300)
    description: Optional[str] = Field(default=None, max_length=2000)
    category: str = Field(..., description="Learning, Career, Health, Personal, Other")
    duration_days: int = Field(..., ge=1, le=3650)
    daily_hours: float = Field(..., ge=0.5, le=24.0)
    skill_level: str = Field(..., description="Beginner, Intermediate, Advanced")
