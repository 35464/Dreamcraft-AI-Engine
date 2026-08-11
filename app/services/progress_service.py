"""
DreamCraft AI - Progress Service
Aggregates progress statistics across tasks, tests, and streaks.
"""
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.progress import StreakRecord
from app.models.task import Task, TaskCompletion
from app.models.test import TestSubmission
from app.services.task_service import get_streak
from app.utils.date_utils import (
    completion_percentage,
    days_remaining,
    days_since_start,
)
from app.utils.json_utils import from_json_string


def get_progress(db: Session, goal: Goal) -> dict:
    """
    Aggregate all progress statistics for a goal.
    Returns a dict suitable for display and AI analysis.
    """
    # Task counts
    total_tasks = db.query(Task).filter(Task.goal_id == goal.id).count()
    completed_tasks = (
        db.query(Task)
        .filter(Task.goal_id == goal.id, Task.status == "complete")
        .count()
    )
    pending_tasks = total_tasks - completed_tasks

    # Task completion rate
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0.0

    # Streak
    streak = get_streak(db, goal.id)

    # Test scores
    submissions = (
        db.query(TestSubmission)
        .filter(TestSubmission.goal_id == goal.id)
        .all()
    )
    tests_taken = len(submissions)
    avg_score = 0.0
    score_trend = []
    if submissions:
        scores = []
        for sub in submissions:
            if sub.max_score and sub.max_score > 0:
                pct = (sub.score / sub.max_score) * 100
                scores.append(pct)
                score_trend.append(round(pct, 1))
        if scores:
            avg_score = sum(scores) / len(scores)

    # Weak and mastered topics from feedback
    weak_topics: set = set()
    mastered_topics: set = set()
    for sub in submissions:
        feedback_data = from_json_string(sub.feedback_json) if sub.feedback_json else []
        if not feedback_data:
            continue
        for item in feedback_data:
            for area in item.get("weak_areas", []):
                if area.strip():
                    weak_topics.add(area.strip())
            if item.get("is_correct"):
                topic = item.get("topic") or item.get("question", "")[:40]
                if topic:
                    mastered_topics.add(topic)

    # Missed days (days with no completions)
    days_elapsed = days_since_start(goal)
    completion_dates = set()
    completions = (
        db.query(TaskCompletion)
        .filter(TaskCompletion.goal_id == goal.id)
        .all()
    )
    for c in completions:
        completion_dates.add(c.completed_at.date())
    missed_days = max(0, days_elapsed - len(completion_dates))

    # Total time spent
    time_result = (
        db.query(func.sum(TaskCompletion.time_spent_minutes))
        .filter(TaskCompletion.goal_id == goal.id)
        .scalar()
    )
    total_time_minutes = time_result or 0

    return {
        "goal_id": goal.id,
        "goal_title": goal.title,
        "days_elapsed": days_elapsed,
        "days_remaining": days_remaining(goal),
        "progress_pct": completion_percentage(goal),
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": round(completion_rate, 1),
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak,
        "total_active_days": streak.total_active_days,
        "missed_days": missed_days,
        "tests_taken": tests_taken,
        "avg_score": round(avg_score, 1),
        "score_trend": score_trend,
        "weak_topics": sorted(weak_topics),
        "mastered_topics": sorted(mastered_topics),
        "total_time_minutes": total_time_minutes,
    }
