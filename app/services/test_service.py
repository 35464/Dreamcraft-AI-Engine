"""
DreamCraft AI - Test Service
Handles weekly test generation, submission, and grading.
"""
import json
from datetime import date, datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.task import Task
from app.models.test import TestSubmission, WeeklyTest
from app.services.ai_service import ai_service
from app.utils.date_utils import week_number_for_goal
from app.utils.display import console, get_spinner
from app.utils.json_utils import from_json_string, to_json_string


def generate_weekly_test(db: Session, goal: Goal) -> WeeklyTest:
    """
    Generate a weekly test based on completed tasks from the last 7 days.
    Saves and returns the test.
    """
    week_num = week_number_for_goal(goal)
    end_date = date.today()
    start_date = end_date - timedelta(days=7)

    # Get completed tasks from the last 7 days
    completed_tasks = (
        db.query(Task)
        .filter(
            Task.goal_id == goal.id,
            Task.date >= start_date,
            Task.date <= end_date,
            Task.status == "complete",
        )
        .all()
    )

    # Build summary of covered topics
    if completed_tasks:
        topics = [t.title for t in completed_tasks]
        summary = f"Completed tasks this week:\n" + "\n".join(f"- {t}" for t in topics)
    else:
        summary = f"Goal: {goal.title} — Week {week_num} content"

    with get_spinner("📝 AI is generating your weekly test...") as progress:
        progress.add_task("")
        test_response = ai_service.generate_weekly_test(
            goal=goal,
            completed_tasks_summary=summary,
            week_number=week_num,
        )

    test = WeeklyTest(
        goal_id=goal.id,
        week_number=week_num,
        questions_json=to_json_string(test_response.model_dump()),
    )
    db.add(test)
    db.flush()
    db.refresh(test)
    return test


def get_latest_test(db: Session, goal_id: int) -> Optional[WeeklyTest]:
    """Get the most recent weekly test for a goal."""
    return (
        db.query(WeeklyTest)
        .filter(WeeklyTest.goal_id == goal_id)
        .order_by(WeeklyTest.created_at.desc())
        .first()
    )


def get_test_by_id(db: Session, test_id: int) -> Optional[WeeklyTest]:
    """Get a specific test by ID."""
    return db.query(WeeklyTest).filter(WeeklyTest.id == test_id).first()


def submit_test(
    db: Session,
    test: WeeklyTest,
    user_answers: list[dict],
) -> TestSubmission:
    """
    Grade and submit a test.
    - Objective questions (mcq, true_false, fill_blank) are auto-graded.
    - Short-answer and scenario questions are graded by AI.
    Returns a TestSubmission with scores and feedback.
    """
    questions_data = from_json_string(test.questions_json)
    if not questions_data:
        raise ValueError("Test data is corrupted.")

    questions = questions_data.get("questions", [])
    total_score = 0.0
    max_total = 0.0
    feedback_list = []

    for i, question in enumerate(questions):
        q_type = question.get("type", "mcq")
        correct = question.get("correct_answer", "").strip().lower()
        user_ans = user_answers[i].get("answer", "").strip() if i < len(user_answers) else ""

        if q_type in ("mcq", "true_false", "fill_blank"):
            max_total += 1.0
            is_correct = user_ans.lower() == correct.lower() or correct in user_ans.lower()
            score = 1.0 if is_correct else 0.0
            total_score += score
            feedback_list.append(
                {
                    "question_index": i,
                    "question": question.get("question"),
                    "user_answer": user_ans,
                    "correct_answer": question.get("correct_answer"),
                    "is_correct": is_correct,
                    "explanation": question.get("explanation", ""),
                    "score": score,
                    "max_score": 1.0,
                }
            )
        else:
            # Short answer / scenario — use AI grading
            max_total += 10.0
            with get_spinner(f"🤖 AI grading question {i + 1}...") as progress:
                progress.add_task("")
                try:
                    grading = ai_service.grade_short_answer(
                        question=question.get("question", ""),
                        correct_answer=question.get("correct_answer", ""),
                        user_answer=user_ans,
                        topic=question.get("topic", ""),
                    )
                    score = grading.score
                    total_score += score
                    feedback_list.append(
                        {
                            "question_index": i,
                            "question": question.get("question"),
                            "user_answer": user_ans,
                            "correct_answer": grading.corrected_answer,
                            "score": score,
                            "max_score": grading.max_score,
                            "feedback": grading.feedback,
                            "weak_areas": grading.weak_areas,
                        }
                    )
                    max_total = max_total - 10.0 + grading.max_score
                except Exception as e:
                    console.print(f"[warning]⚠ Could not AI-grade question {i + 1}: {e}[/warning]")
                    feedback_list.append(
                        {
                            "question_index": i,
                            "question": question.get("question"),
                            "user_answer": user_ans,
                            "score": 0,
                            "max_score": 10,
                            "feedback": "Could not grade automatically.",
                        }
                    )

    submission = TestSubmission(
        test_id=test.id,
        goal_id=test.goal_id,
        answers_json=to_json_string(user_answers),
        score=total_score,
        max_score=max_total,
        feedback_json=to_json_string(feedback_list),
        submitted_at=datetime.now(),
    )
    db.add(submission)
    db.flush()
    db.refresh(submission)
    return submission


def get_test_history(db: Session, goal_id: int) -> list[TestSubmission]:
    """Get all test submissions for a goal, most recent first."""
    return (
        db.query(TestSubmission)
        .filter(TestSubmission.goal_id == goal_id)
        .order_by(TestSubmission.submitted_at.desc())
        .all()
    )
