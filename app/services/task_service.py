"""
DreamCraft AI - Task Service
Handles daily task generation, retrieval, and completion tracking.
"""
from datetime import date, datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.progress import StreakRecord
from app.models.task import Task, TaskCompletion
from app.services.ai_service import ai_service
from app.services.roadmap_service import get_roadmap, get_week_context
from app.utils.date_utils import week_number_for_goal
from app.utils.display import get_spinner
from app.utils.json_utils import to_json_string


def generate_daily_tasks(db: Session, goal: Goal, target_date: Optional[date] = None) -> list[Task]:
    """
    Generate AI tasks for a given date (default: today).
    Saves tasks to the database and returns them.
    """
    if target_date is None:
        target_date = date.today()

    # Check if tasks already exist for this date
    existing = (
        db.query(Task)
        .filter(Task.goal_id == goal.id, Task.date == target_date)
        .all()
    )
    if existing:
        return existing

    # Get roadmap context for the current week
    week_num = week_number_for_goal(goal)
    roadmap = get_roadmap(db, goal.id)
    context = get_week_context(roadmap, week_num) if roadmap else "No roadmap context."

    with get_spinner("📚 AI is generating your daily tasks...") as progress:
        progress.add_task("")
        task_response = ai_service.generate_daily_tasks(
            goal=goal,
            roadmap_context=context,
            target_date=str(target_date),
            week_number=week_num,
        )

    tasks = []
    for task_item in task_response.tasks:
        task = Task(
            goal_id=goal.id,
            date=target_date,
            title=task_item.title,
            task_type=task_item.type,
            estimated_minutes=task_item.estimated_minutes,
            difficulty=task_item.difficulty,
            content_json=to_json_string(task_item.model_dump()),
            status="pending",
        )
        db.add(task)
        tasks.append(task)

    db.flush()
    for task in tasks:
        db.refresh(task)

    return tasks


def get_tasks_for_date(db: Session, goal_id: int, target_date: date) -> list[Task]:
    """Get all tasks for a goal on a specific date."""
    return (
        db.query(Task)
        .filter(Task.goal_id == goal_id, Task.date == target_date)
        .order_by(Task.id)
        .all()
    )


def get_tasks_for_period(
    db: Session, goal_id: int, start_date: date, end_date: date
) -> list[Task]:
    """Get all tasks for a goal within a date range."""
    return (
        db.query(Task)
        .filter(
            Task.goal_id == goal_id,
            Task.date >= start_date,
            Task.date <= end_date,
        )
        .order_by(Task.date, Task.id)
        .all()
    )


def complete_task(
    db: Session, task: Task, time_spent_minutes: int
) -> TaskCompletion:
    """
    Mark a task as complete and record the completion.
    Also updates the streak record for the goal.
    """
    task.status = "complete"
    db.flush()

    completion = TaskCompletion(
        task_id=task.id,
        goal_id=task.goal_id,
        completed_at=datetime.now(),
        time_spent_minutes=time_spent_minutes,
    )
    db.add(completion)
    db.flush()

    # Update streak
    _update_streak(db, task.goal_id)

    db.refresh(completion)
    return completion


def _update_streak(db: Session, goal_id: int) -> None:
    """Update the streak record when a task is completed."""
    today = date.today()
    streak = db.query(StreakRecord).filter(StreakRecord.goal_id == goal_id).first()

    if not streak:
        streak = StreakRecord(
            goal_id=goal_id,
            current_streak=1,
            longest_streak=1,
            last_active_date=today,
            total_active_days=1,
        )
        db.add(streak)
        return

    if streak.last_active_date == today:
        return  # Already counted today

    yesterday = today - timedelta(days=1)
    if streak.last_active_date == yesterday:
        streak.current_streak += 1
    else:
        streak.current_streak = 1

    streak.total_active_days += 1
    streak.last_active_date = today
    if streak.current_streak > streak.longest_streak:
        streak.longest_streak = streak.current_streak


def get_streak(db: Session, goal_id: int) -> StreakRecord:
    """Get or create a streak record for a goal."""
    streak = db.query(StreakRecord).filter(StreakRecord.goal_id == goal_id).first()
    if not streak:
        streak = StreakRecord(
            goal_id=goal_id,
            current_streak=0,
            longest_streak=0,
            total_active_days=0,
        )
        db.add(streak)
        db.flush()
    return streak
