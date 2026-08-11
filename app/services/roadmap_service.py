"""
DreamCraft AI - Roadmap Service
Handles AI roadmap generation and retrieval.
"""
import json
from typing import Optional

from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.roadmap import Roadmap
from app.services.ai_service import ai_service
from app.utils.display import get_spinner
from app.utils.json_utils import from_json_string, to_json_string


def generate_and_save_roadmap(db: Session, goal: Goal) -> Roadmap:
    """
    Generate an AI roadmap for the given goal and save it to the database.
    If a roadmap already exists, it is replaced.
    """
    goal_data = {
        "title": goal.title,
        "description": goal.description,
        "category": goal.category,
        "duration_days": goal.duration_days,
        "daily_hours": goal.daily_hours,
        "skill_level": goal.skill_level,
    }

    with get_spinner("🗺️  AI is generating your roadmap...") as progress:
        progress.add_task("")
        roadmap_response = ai_service.generate_roadmap(goal_data)

    # Remove existing roadmap if any
    existing = db.query(Roadmap).filter(Roadmap.goal_id == goal.id).first()
    if existing:
        db.delete(existing)
        db.flush()

    roadmap = Roadmap(
        goal_id=goal.id,
        content_json=to_json_string(roadmap_response.model_dump()),
    )
    db.add(roadmap)
    db.flush()
    db.refresh(roadmap)
    return roadmap


def get_roadmap(db: Session, goal_id: int) -> Optional[Roadmap]:
    """Get the roadmap for a goal."""
    return db.query(Roadmap).filter(Roadmap.goal_id == goal_id).first()


def get_week_context(roadmap: Roadmap, week_number: int) -> str:
    """
    Extract the topics and milestone for a specific week from the roadmap.
    Returns a formatted string for use in AI prompts.
    """
    data = from_json_string(roadmap.content_json)
    if not data:
        return "No roadmap context available."

    phases = data.get("phases", [])
    for phase in phases:
        for week in phase.get("weeks", []):
            if week.get("week_number") == week_number:
                topics = ", ".join(week.get("topics", []))
                milestone = week.get("milestone", "")
                return (
                    f"Phase: {phase.get('title', '')}\n"
                    f"Week {week_number} Topics: {topics}\n"
                    f"Week Milestone: {milestone}"
                )

    # If specific week not found, use the last available week's context
    if phases:
        last_phase = phases[-1]
        if last_phase.get("weeks"):
            last_week = last_phase["weeks"][-1]
            topics = ", ".join(last_week.get("topics", []))
            return (
                f"Phase: {last_phase.get('title', '')} (Advanced)\n"
                f"Topics: {topics}\n"
                f"Milestone: {last_week.get('milestone', '')}"
            )

    return "Advanced practice and consolidation."
