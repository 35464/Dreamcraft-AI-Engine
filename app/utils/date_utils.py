"""
DreamCraft AI - Date Utilities
Helper functions for date calculations across the app.
"""
from datetime import date, datetime, timedelta

from app.models.goal import Goal


def today() -> date:
    """Return today's date."""
    return date.today()


def now() -> datetime:
    """Return the current datetime."""
    return datetime.now()


def days_since_start(goal: Goal) -> int:
    """Calculate how many days have passed since a goal started."""
    delta = today() - goal.start_date
    return max(0, delta.days)


def week_number_for_goal(goal: Goal) -> int:
    """Calculate the current week number for a goal (1-indexed)."""
    days = days_since_start(goal)
    return (days // 7) + 1


def goal_end_date(goal: Goal) -> date:
    """Calculate the planned end date of a goal."""
    return goal.start_date + timedelta(days=goal.duration_days)


def days_remaining(goal: Goal) -> int:
    """Calculate how many days remain for a goal."""
    end = goal_end_date(goal)
    delta = end - today()
    return max(0, delta.days)


def completion_percentage(goal: Goal) -> float:
    """Calculate % of goal duration completed (0.0 to 100.0)."""
    if goal.duration_days <= 0:
        return 0.0
    days = days_since_start(goal)
    pct = (days / goal.duration_days) * 100.0
    return min(100.0, round(pct, 1))


def format_date(d: date) -> str:
    """Format a date as a readable string."""
    return d.strftime("%B %d, %Y")


def format_duration(days: int) -> str:
    """Format a number of days into a human-readable duration string."""
    if days < 7:
        return f"{days} day{'s' if days != 1 else ''}"
    elif days < 30:
        weeks = days // 7
        return f"{weeks} week{'s' if weeks != 1 else ''}"
    elif days < 365:
        months = days // 30
        return f"{months} month{'s' if months != 1 else ''}"
    else:
        years = days // 365
        months = (days % 365) // 30
        if months:
            return f"{years} year{'s' if years != 1 else ''} {months} month{'s' if months != 1 else ''}"
        return f"{years} year{'s' if years != 1 else ''}"
