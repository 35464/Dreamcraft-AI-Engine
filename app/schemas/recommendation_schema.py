"""
DreamCraft AI - Recommendation Schemas (Pydantic)
Validates AI responses for duration and strategy recommendations.
"""
from pydantic import BaseModel, Field


class RecommendationResponse(BaseModel):
    """Validates Gemini's duration recommendation response."""
    recommendation: str = Field(
        ...,
        description=(
            "One of: reduce_duration, keep_same, increase_duration, pause_recalibrate"
        ),
    )
    suggested_duration_days: int = Field(..., ge=1)
    reason: str
    action_steps: list[str] = Field(default_factory=list)
