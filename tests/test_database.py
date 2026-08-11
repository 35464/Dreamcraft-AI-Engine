"""
Tests - Database Connection and Table Creation
"""
import pytest
from sqlalchemy import inspect, text

from app.database import engine, init_db


def test_database_connection():
    """Test that the database engine connects successfully."""
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        assert result.fetchone()[0] == 1


def test_init_db_creates_tables():
    """Test that init_db creates all expected tables."""
    init_db()
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    expected_tables = [
        "users",
        "goals",
        "roadmaps",
        "daily_tasks",
        "task_completions",
        "weekly_tests",
        "test_submissions",
        "ai_recommendations",
        "streak_records",
    ]

    for table in expected_tables:
        assert table in tables, f"Expected table '{table}' not found. Found: {tables}"


def test_database_url_is_sqlite():
    """Test that we're using SQLite (not a real DB) in test environment."""
    from app.config import settings
    assert "sqlite" in settings.DATABASE_URL
