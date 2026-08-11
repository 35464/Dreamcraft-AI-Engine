"""
Tests - AI Duration Advisor with Mocked Gemini Response
"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import date, timedelta

from app.database import init_db, SessionLocal
from app.models.goal import Goal
from app.models.user import User
from app.schemas.recommendation_schema import RecommendationResponse


@pytest.fixture(autouse=True)
def setup_db():
    """Initialize database tables before each test."""
    init_db()


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture
def test_goal(db_session):
    """Create a test user and goal."""
    user = User(name="Advisor Test User", email="advisortest@dreamcraft.ai")
    db_session.add(user)
    db_session.flush()

    goal = Goal(
        user_id=user.id,
        title="Learn Python in 90 Days",
        description="Test goal",
        category="Learning",
        duration_days=90,
        daily_hours=2,
        skill_level="Beginner",
        start_date=date.today() - timedelta(days=14),
        status="active",
    )
    db_session.add(goal)
    db_session.flush()
    return goal


@pytest.fixture
def mock_recommendation():
    """Mock AI recommendation response."""
    return RecommendationResponse(
        recommendation="keep_same",
        suggested_duration_days=90,
        reason="The student is on track with consistent progress.",
        action_steps=[
            "Continue daily practice sessions",
            "Focus on weak areas from test feedback",
            "Start a small project in week 3",
        ],
    )


class TestAdvisorService:
    def test_recommendation_saved_to_database(
        self, db_session, test_goal, mock_recommendation
    ):
        """Test that recommendation is saved to DB with correct fields."""
        with patch(
            "app.services.advisor_service.ai_service.generate_duration_recommendation",
            return_value=mock_recommendation,
        ):
            from app.services.advisor_service import generate_recommendation

            rec = generate_recommendation(db_session, test_goal)

        assert rec.id is not None
        assert rec.goal_id == test_goal.id
        assert rec.recommendation_type == "keep_same"
        assert rec.suggested_duration_days == 90
        assert "on track" in rec.message.lower()

    def test_recommendation_types_are_valid(self, db_session, test_goal):
        """Test all valid recommendation types."""
        valid_types = [
            "reduce_duration",
            "keep_same",
            "increase_duration",
            "pause_recalibrate",
        ]

        for rec_type in valid_types:
            mock_rec = RecommendationResponse(
                recommendation=rec_type,
                suggested_duration_days=90,
                reason=f"Testing {rec_type}",
                action_steps=["Step 1"],
            )
            assert mock_rec.recommendation == rec_type

    def test_get_latest_recommendation(self, db_session, test_goal, mock_recommendation):
        """Test retrieval of the most recent recommendation."""
        with patch(
            "app.services.advisor_service.ai_service.generate_duration_recommendation",
            return_value=mock_recommendation,
        ):
            from app.services.advisor_service import (
                generate_recommendation,
                get_latest_recommendation,
            )

            generate_recommendation(db_session, test_goal)
            latest = get_latest_recommendation(db_session, test_goal.id)

        assert latest is not None
        assert latest.goal_id == test_goal.id
