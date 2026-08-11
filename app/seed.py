"""
DreamCraft AI - Seed Data
Optional script to populate the database with demo data for testing.
"""
from datetime import date, timedelta

from app.database import get_db, init_db
from app.models.goal import Goal
from app.models.task import Task, TaskCompletion
from app.models.user import User
from app.utils.display import console, print_success


def seed() -> None:
    """Seed the database with a demo user and goal."""
    init_db()
    with get_db() as db:
        # Check if already seeded
        existing = db.query(User).filter(User.email == "demo@dreamcraft.ai").first()
        if existing:
            console.print("[yellow]Demo data already exists. Skipping seed.[/yellow]")
            return

        # Create demo user
        user = User(name="Demo User", email="demo@dreamcraft.ai")
        db.add(user)
        db.flush()

        # Create demo goal
        goal = Goal(
            user_id=user.id,
            title="Learn Python in 90 Days",
            description="Master Python programming from basics to intermediate level",
            category="Learning",
            duration_days=90,
            daily_hours=2,
            skill_level="Beginner",
            difficulty="Intermediate",
            start_date=date.today() - timedelta(days=7),
            status="active",
            notes="Great goal! Python is one of the most versatile languages.",
        )
        db.add(goal)
        db.flush()

        # Create a few demo tasks
        task_data = [
            ("Introduction to Python & Setup", "Learn", 30, "Beginner"),
            ("Variables and Data Types", "Learn", 25, "Beginner"),
            ("Basic Input/Output", "Practice", 20, "Beginner"),
        ]
        tasks = []
        for title, t_type, mins, diff in task_data:
            task = Task(
                goal_id=goal.id,
                date=date.today() - timedelta(days=7),
                title=title,
                task_type=t_type,
                estimated_minutes=mins,
                difficulty=diff,
                status="complete",
            )
            db.add(task)
            tasks.append(task)
        db.flush()

        # Add completions
        for task in tasks:
            db.add(TaskCompletion(
                task_id=task.id,
                goal_id=goal.id,
                completed_at=date.today() - timedelta(days=7),
                time_spent_minutes=task.estimated_minutes,
            ))

    print_success("Demo data seeded! User: demo@dreamcraft.ai")


if __name__ == "__main__":
    seed()
