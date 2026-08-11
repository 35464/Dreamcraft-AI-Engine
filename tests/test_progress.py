"""
Tests - Progress Calculation Logic
"""
import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock

from app.utils.date_utils import (
    completion_percentage,
    days_remaining,
    days_since_start,
    format_duration,
    week_number_for_goal,
)


def make_mock_goal(start_offset_days: int = 0, duration_days: int = 90) -> MagicMock:
    """Create a mock Goal object for testing date utilities."""
    goal = MagicMock()
    goal.start_date = date.today() - timedelta(days=start_offset_days)
    goal.duration_days = duration_days
    return goal


class TestDaysSinceStart:
    def test_zero_days_on_start_date(self):
        goal = make_mock_goal(start_offset_days=0)
        assert days_since_start(goal) == 0

    def test_seven_days_after_start(self):
        goal = make_mock_goal(start_offset_days=7)
        assert days_since_start(goal) == 7

    def test_never_negative(self):
        goal = make_mock_goal(start_offset_days=0, duration_days=30)
        assert days_since_start(goal) >= 0


class TestWeekNumber:
    def test_week_one_on_day_zero(self):
        goal = make_mock_goal(start_offset_days=0)
        assert week_number_for_goal(goal) == 1

    def test_week_two_on_day_seven(self):
        goal = make_mock_goal(start_offset_days=7)
        assert week_number_for_goal(goal) == 2

    def test_week_four_on_day_twentyone(self):
        goal = make_mock_goal(start_offset_days=21)
        assert week_number_for_goal(goal) == 4


class TestCompletionPercentage:
    def test_zero_percent_on_start(self):
        goal = make_mock_goal(start_offset_days=0, duration_days=90)
        pct = completion_percentage(goal)
        assert pct == 0.0

    def test_fifty_percent_at_halfway(self):
        goal = make_mock_goal(start_offset_days=45, duration_days=90)
        pct = completion_percentage(goal)
        assert pct == 50.0

    def test_capped_at_100_when_overdue(self):
        goal = make_mock_goal(start_offset_days=100, duration_days=90)
        pct = completion_percentage(goal)
        assert pct == 100.0

    def test_handles_zero_duration(self):
        goal = make_mock_goal(start_offset_days=0, duration_days=0)
        pct = completion_percentage(goal)
        assert pct == 0.0


class TestFormatDuration:
    def test_formats_days(self):
        assert "day" in format_duration(1)
        assert "5 days" == format_duration(5)

    def test_formats_weeks(self):
        result = format_duration(14)
        assert "2 weeks" == result

    def test_formats_months(self):
        result = format_duration(90)
        assert "month" in result

    def test_formats_years(self):
        result = format_duration(365)
        assert "year" in result


class TestDaysRemaining:
    def test_full_duration_on_start(self):
        goal = make_mock_goal(start_offset_days=0, duration_days=30)
        remaining = days_remaining(goal)
        assert remaining == 30

    def test_half_remaining_at_midpoint(self):
        goal = make_mock_goal(start_offset_days=15, duration_days=30)
        remaining = days_remaining(goal)
        assert remaining == 15

    def test_zero_when_overdue(self):
        goal = make_mock_goal(start_offset_days=40, duration_days=30)
        remaining = days_remaining(goal)
        assert remaining == 0
