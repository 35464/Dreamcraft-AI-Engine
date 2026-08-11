"""
DreamCraft AI - Goal Service
Handles goal creation, listing, and management.
"""
from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.user import User
from app.services.ai_service import ai_service
from app.utils.display import console, get_spinner


def create_user(db: Session, name: str, email: str) -> User:
    """Create a new user in the database."""
    user = User(name=name, email=email)
    db.add(user)
    db.flush()
    db.refresh(user)
    return user


def get_or_create_user(db: Session, name: str, email: str) -> User:
    """Get existing user by email or create a new one."""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = create_user(db, name, email)
    return user


def get_default_user(db: Session) -> Optional[User]:
    """Get the first user (for single-user console mode)."""
    return db.query(User).first()


def create_goal(db: Session, user_id: int, goal_input: dict) -> Goal:
    """
    Create a new goal with AI refinement.
    Calls Gemini to validate and improve the goal before saving.
    """
    with get_spinner("🤖 AI is refining your goal...") as progress:
        progress.add_task("")
        refined = ai_service.refine_goal(goal_input)

    goal = Goal(
        user_id=user_id,
        title=refined.refined_title,
        description=refined.refined_description,
        category=goal_input.get("category", refined.category),
        duration_days=goal_input["duration_days"],
        daily_hours=goal_input["daily_hours"],
        skill_level=goal_input["skill_level"],
        difficulty=refined.difficulty,
        start_date=date.today(),
        status="active",
        notes=refined.notes,
    )
    db.add(goal)
    db.flush()
    db.refresh(goal)
    return goal, refined


def list_goals(db: Session, user_id: int, status: Optional[str] = None) -> list[Goal]:
    """List all goals for a user, optionally filtered by status."""
    query = db.query(Goal).filter(Goal.user_id == user_id)
    if status:
        query = query.filter(Goal.status == status)
    return query.order_by(Goal.created_at.desc()).all()


def get_goal_by_id(db: Session, goal_id: int) -> Optional[Goal]:
    """Get a specific goal by ID."""
    return db.query(Goal).filter(Goal.id == goal_id).first()


def mark_goal_complete(db: Session, goal_id: int) -> Optional[Goal]:
    """Mark a goal as completed."""
    goal = get_goal_by_id(db, goal_id)
    if goal:
        goal.status = "completed"
        db.flush()
    return goal


def pause_goal(db: Session, goal_id: int) -> Optional[Goal]:
    """Pause an active goal."""
    goal = get_goal_by_id(db, goal_id)
    if goal:
        goal.status = "paused"
        db.flush()
    return goal
