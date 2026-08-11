"""
DreamCraft AI - Advisor Service
Handles AI-powered duration and strategy recommendations.
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.recommendation import AIRecommendation
from app.services.ai_service import ai_service
from app.services.progress_service import get_progress
from app.utils.display import get_spinner
from app.utils.json_utils import to_json_string


def generate_recommendation(db: Session, goal: Goal) -> AIRecommendation:
    """
    Analyze the user's progress and generate an AI duration recommendation.
    Saves and returns the recommendation.
    """
    progress_data = get_progress(db, goal)

    with get_spinner("🤖 AI is analyzing your progress...") as progress:
        progress.add_task("")
        rec_response = ai_service.generate_duration_recommendation(
            goal=goal,
            progress_data=progress_data,
        )

    recommendation = AIRecommendation(
        goal_id=goal.id,
        recommendation_type=rec_response.recommendation,
        message=rec_response.reason,
        suggested_duration_days=rec_response.suggested_duration_days,
        content_json=to_json_string(rec_response.model_dump()),
    )
    db.add(recommendation)
    db.flush()
    db.refresh(recommendation)
    return recommendation


def get_latest_recommendation(db: Session, goal_id: int) -> Optional[AIRecommendation]:
    """Get the most recent AI recommendation for a goal."""
    return (
        db.query(AIRecommendation)
        .filter(AIRecommendation.goal_id == goal_id)
        .order_by(AIRecommendation.created_at.desc())
        .first()
    )
