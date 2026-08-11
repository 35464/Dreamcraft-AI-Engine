"""
Tests - Goal Creation with Mocked AI Service
"""
import pytest
from datetime import date
from unittest.mock import MagicMock, patch

from app.database import init_db, SessionLocal
from app.models.goal import Goal
from app.models.user import User
from app.schemas.goal_schema import GoalRefinementResponse


@pytest.fixture(autouse=True)
def setup_db():
    """Initialize database tables before each test."""
    init_db()


@pytest.fixture
def db_session():
    """Provide a database session for tests."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    user = User(name="Test User", email="testuser@dreamcraft.ai")
    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def mock_refined_goal():
    """Mock Gemini AI refinement response."""
    return GoalRefinementResponse(
        refined_title="Master Python Programming in 90 Days",
        refined_description="A structured plan to learn Python from basics to intermediate.",
        category="Learning",
        difficulty="Intermediate",
        realistic=True,
        notes="This is achievable with 2 hours daily. Focus on practical projects.",
    )


class TestGoalCreation:
    def test_goal_saved_to_database(self, db_session, test_user, mock_refined_goal):
        """Test that a goal is correctly saved to the database."""
        with patch(
            "app.services.goal_service.ai_service.refine_goal",
            return_value=mock_refined_goal,
        ):
            from app.services.goal_service import create_goal

            goal, refined = create_goal(
                db_session,
                test_user.id,
                {
                    "title": "Learn Python",
                    "description": "Become a Python developer",
                    "category": "Learning",
                    "duration_days": 90,
                    "daily_hours": 2.0,
                    "skill_level": "Beginner",
                },
            )

        assert goal.id is not None
        assert goal.title == mock_refined_goal.refined_title
        assert goal.duration_days == 90
        assert goal.skill_level == "Beginner"
        assert goal.status == "active"
        assert goal.start_date == date.today()

    def test_goal_uses_refined_title(self, db_session, test_user, mock_refined_goal):
        """Test that the AI-refined title is used, not the raw user input."""
        with patch(
            "app.services.goal_service.ai_service.refine_goal",
            return_value=mock_refined_goal,
        ):
            from app.services.goal_service import create_goal

            goal, _ = create_goal(
                db_session,
                test_user.id,
                {
                    "title": "learn python",  # lowercase, vague
                    "description": "",
                    "category": "Learning",
                    "duration_days": 90,
                    "daily_hours": 2.0,
                    "skill_level": "Beginner",
                },
            )

        assert goal.title == "Master Python Programming in 90 Days"

    def test_list_goals_returns_user_goals(self, db_session, test_user, mock_refined_goal):
        """Test that list_goals returns goals for the correct user."""
        with patch(
            "app.services.goal_service.ai_service.refine_goal",
            return_value=mock_refined_goal,
        ):
            from app.services.goal_service import create_goal, list_goals

            create_goal(
                db_session,
                test_user.id,
                {
                    "title": "Learn Python",
                    "description": "",
                    "category": "Learning",
                    "duration_days": 90,
                    "daily_hours": 2.0,
                    "skill_level": "Beginner",
                },
            )

            goals = list_goals(db_session, test_user.id)

        assert len(goals) >= 1
        assert any(g.user_id == test_user.id for g in goals)
