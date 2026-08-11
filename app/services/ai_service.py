"""
DreamCraft AI - AI Service
Core Gemini API integration for all AI-powered features.

Designed to be easily swappable with Claude API later.
"""
import json
import time
from typing import Any, Optional

import google.genai as genai
from google.genai import types as genai_types

from app.config import settings
from app.schemas.goal_schema import GoalRefinementResponse, RoadmapResponse
from app.schemas.recommendation_schema import RecommendationResponse
from app.schemas.task_schema import TaskListResponse
from app.schemas.test_schema import GradingResponse, TestQuestionsResponse
from app.utils.json_utils import safe_parse_json


class AIServiceError(Exception):
    """Raised when the AI service encounters an unrecoverable error."""
    pass


class AIService:
    """
    Gemini-powered AI service for DreamCraft AI.

    All public methods accept plain Python dicts/objects and return
    validated Pydantic model instances — making it easy to swap
    the underlying AI provider (e.g., Claude) without changing callers.
    """

    def __init__(self) -> None:
        self._client: Optional[genai.Client] = None
        self._groq_client: Optional[Any] = None

    def _get_client(self) -> genai.Client:
        """Lazily initialize the Gemini client (validates key on first use)."""
        if self._client is None:
            settings.validate_api_key()
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        return self._client

    def _get_groq_client(self) -> Any:
        """Lazily initialize the Groq client (validates key on first use)."""
        if self._groq_client is None:
            settings.validate_api_key()
            from groq import Groq
            self._groq_client = Groq(api_key=settings.GROQ_API_KEY)
        return self._groq_client

    # ─── Private helpers ──────────────────────────────────────────────────────

    def _call(self, prompt: str) -> str:
        """Send a prompt to the configured AI provider and return the raw text response."""
        if settings.AI_PROVIDER == "groq":
            return self._call_groq(prompt)
        return self._call_gemini(prompt)

    def _call_groq(self, prompt: str) -> str:
        """Send a prompt to Groq and return the raw text response."""
        client = self._get_groq_client()
        max_retries = 5
        backoff_factor = 3.0

        for attempt in range(max_retries):
            try:
                response = client.chat.completions.create(
                    model=settings.GROQ_MODEL,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"} if "json" in prompt.lower() else None,
                )
                return response.choices[0].message.content or ""
            except Exception as e:
                error_msg = str(e)
                is_transient = (
                    "429" in error_msg
                    or "503" in error_msg
                    or "rate limit" in error_msg.lower()
                    or "overloaded" in error_msg.lower()
                )

                if is_transient and attempt < max_retries - 1:
                    sleep_time = backoff_factor**attempt
                    time.sleep(sleep_time)
                    continue

                if "429" in error_msg or "rate limit" in error_msg.lower():
                    raise AIServiceError(
                        "Groq API rate limit reached. Please wait a moment and try again."
                    ) from e
                if "API_KEY" in error_msg or "api key" in error_msg.lower() or "unauthorized" in error_msg.lower():
                    raise AIServiceError(
                        "Invalid Groq API key. Please check your .env file."
                    ) from e
                raise AIServiceError(f"Groq API error: {error_msg}") from e

    def _call_gemini(self, prompt: str) -> str:
        """Send a prompt to Gemini and return the raw text response."""
        client = self._get_client()
        max_retries = 5
        backoff_factor = 3.0

        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=genai_types.GenerateContentConfig(
                        temperature=0.7,
                        top_p=0.95,
                        top_k=40,
                        max_output_tokens=8192,
                    ),
                )
                return response.text or ""
            except Exception as e:
                error_msg = str(e)
                is_transient = (
                    "429" in error_msg
                    or "503" in error_msg
                    or "quota" in error_msg.lower()
                    or "unavailable" in error_msg.lower()
                    or "overloaded" in error_msg.lower()
                )

                if is_transient and attempt < max_retries - 1:
                    sleep_time = backoff_factor**attempt
                    time.sleep(sleep_time)
                    continue

                if "429" in error_msg or "quota" in error_msg.lower():
                    raise AIServiceError(
                        "Gemini API rate limit reached. Please wait a moment and try again."
                    ) from e
                if "503" in error_msg or "unavailable" in error_msg.lower():
                    raise AIServiceError(
                        "Gemini API is currently overloaded or experiencing high demand. Please try again in a few seconds."
                    ) from e
                if "API_KEY" in error_msg or "api key" in error_msg.lower():
                    raise AIServiceError(
                        "Invalid Gemini API key. Please check your .env file."
                    ) from e
                raise AIServiceError(f"Gemini API error: {error_msg}") from e

    def _call_json(self, prompt: str, retry_on_fail: bool = True) -> dict[str, Any]:
        """
        Call Gemini and parse the JSON response.
        Retries once with a correction prompt if parsing fails.
        """
        raw = self._call(prompt)
        result = safe_parse_json(raw)

        if result is not None:
            return result

        if retry_on_fail:
            # Retry with a correction prompt
            correction_prompt = (
                f"Your previous response was not valid JSON. "
                f"Please respond ONLY with valid JSON, no markdown, no explanation.\n\n"
                f"Original prompt:\n{prompt}\n\n"
                f"Your previous response:\n{raw}\n\n"
                f"Return ONLY the JSON object, nothing else."
            )
            raw2 = self._call(correction_prompt)
            result2 = safe_parse_json(raw2)
            if result2 is not None:
                return result2

        raise AIServiceError(
            f"Gemini returned invalid JSON after retry.\nRaw response:\n{raw[:500]}"
        )

    # ─── Public AI methods ────────────────────────────────────────────────────

    def refine_goal(self, goal_data: dict) -> GoalRefinementResponse:
        """
        Refine and validate a user's goal using AI.
        Returns a validated GoalRefinementResponse.
        """
        prompt = f"""You are an expert life and learning coach.
A user has submitted the following goal. Analyze it and return a refined version.

Goal data:
- Title: {goal_data.get('title')}
- Description: {goal_data.get('description', 'Not provided')}
- Category: {goal_data.get('category')}
- Duration: {goal_data.get('duration_days')} days
- Hours per day: {goal_data.get('daily_hours')}
- Skill level: {goal_data.get('skill_level')}

Return ONLY a JSON object with this exact structure (no markdown, no explanation):
{{
  "refined_title": "Clear, specific, motivating version of the goal title",
  "refined_description": "Detailed description of what will be accomplished",
  "category": "{goal_data.get('category')}",
  "difficulty": "Beginner | Intermediate | Advanced | Expert",
  "realistic": true or false,
  "notes": "Brief coaching notes about this goal's feasibility and tips for success"
}}"""

        data = self._call_json(prompt)
        return GoalRefinementResponse(**data)

    def generate_roadmap(self, goal_data: dict) -> RoadmapResponse:
        """
        Generate a complete learning roadmap for a goal.
        Returns a validated RoadmapResponse with phases and weeks.
        """
        duration_days = goal_data.get("duration_days", 30)
        total_weeks = max(1, duration_days // 7)

        prompt = f"""You are an expert curriculum designer and learning coach.
Create a complete, detailed learning roadmap for this goal.

Goal: {goal_data.get('title')}
Description: {goal_data.get('description', '')}
Category: {goal_data.get('category')}
Duration: {duration_days} days ({total_weeks} weeks)
Hours per day: {goal_data.get('daily_hours')}
Skill level: {goal_data.get('skill_level')}

Create a structured roadmap with 2-4 phases covering all {total_weeks} weeks.
Each phase should logically progress from foundation to mastery.

Return ONLY a JSON object (no markdown, no explanation):
{{
  "phases": [
    {{
      "phase_number": 1,
      "title": "Phase name",
      "description": "What this phase covers and its goals",
      "weeks": [
        {{
          "week_number": 1,
          "topics": ["Topic 1", "Topic 2", "Topic 3"],
          "milestone": "What the learner can do by end of this week"
        }}
      ]
    }}
  ]
}}

Cover all {total_weeks} weeks across the phases."""

        data = self._call_json(prompt)
        return RoadmapResponse(**data)

    def generate_daily_tasks(
        self,
        goal: Any,
        roadmap_context: str,
        target_date: str,
        week_number: int,
    ) -> TaskListResponse:
        """
        Generate 3-5 daily learning tasks for a specific date.
        Returns a validated TaskListResponse.
        """
        prompt = f"""You are an expert AI tutor and lesson planner.
Generate daily learning tasks for a student working on their goal.

Goal: {goal.title}
Category: {goal.category}
Skill level: {goal.skill_level}
Hours available today: {goal.daily_hours}
Week number: {week_number}
Date: {target_date}

Roadmap context for this week:
{roadmap_context}

Generate exactly 3 tasks for today. Each task should be:
- Specific, actionable, and appropriate for the skill level
- Varied in type (Learn, Practice, Review, Project, Quiz)
- Timed to fit within {goal.daily_hours * 60:.0f} total minutes

CRITICAL: Keep all text content (introduction, core_explanation, real_world_analogy, practice_exercise) concise (max 3 sentences / 100 words per field) to ensure the JSON is not truncated.

Return ONLY a JSON object (no markdown, no explanation):
{{
  "tasks": [
    {{
      "title": "Specific task title",
      "type": "Learn",
      "estimated_minutes": 25,
      "difficulty": "Beginner",
      "lesson": {{
        "introduction": "Brief intro to the topic",
        "core_explanation": "Concise explanation of the core concept",
        "real_world_analogy": "Simple real-world comparison",
        "step_by_step": ["Step 1", "Step 2", "Step 3"],
        "common_mistakes": ["Mistake 1", "Mistake 2"],
        "practice_exercise": "A hands-on exercise to practice this"
      }},
      "key_takeaways": ["Takeaway 1", "Takeaway 2"],
      "quick_check": [
        {{"question": "Quick comprehension question?", "answer": "Expected answer"}}
      ]
    }}
  ]
}}"""

        data = self._call_json(prompt)
        return TaskListResponse(**data)

    def generate_weekly_test(
        self,
        goal: Any,
        completed_tasks_summary: str,
        week_number: int,
    ) -> TestQuestionsResponse:
        """
        Generate a weekly test based on completed tasks.
        Returns a validated TestQuestionsResponse.
        """
        prompt = f"""You are an expert examiner and educator.
Create a comprehensive weekly test for a student's progress review.

Goal: {goal.title}
Category: {goal.category}
Week Number: {week_number}
Skill Level: {goal.skill_level}

Topics covered this week:
{completed_tasks_summary}

Create a test with exactly 5 questions using a mix of types:
- 2 Multiple Choice Questions (MCQ)
- 1 True/False question
- 1 Fill in the blank question
- 1 Short answer question

CRITICAL: Keep all question texts, options, explanations, and answers extremely concise (max 2 sentences each) to prevent JSON truncation.

Return ONLY a JSON object (no markdown, no explanation):
{{
  "questions": [
    {{
      "type": "mcq",
      "question": "Concise question?",
      "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"],
      "correct_answer": "A. Option A",
      "explanation": "Why this is correct",
      "topic": "Topic"
    }},
    {{
      "type": "true_false",
      "question": "Statement to evaluate",
      "options": ["True", "False"],
      "correct_answer": "True",
      "explanation": "Explanation",
      "topic": "Topic"
    }},
    {{
      "type": "fill_blank",
      "question": "The ___ is the basic unit.",
      "options": [],
      "correct_answer": "Expected fill-in answer",
      "explanation": "Explanation",
      "topic": "Topic"
    }},
    {{
      "type": "short_answer",
      "question": "Explain concisely...",
      "options": [],
      "correct_answer": "Model answer",
      "explanation": "Key points",
      "topic": "Topic"
    }}
  ]
}}"""

        data = self._call_json(prompt)
        return TestQuestionsResponse(**data)

    def grade_short_answer(
        self,
        question: str,
        correct_answer: str,
        user_answer: str,
        topic: str,
    ) -> GradingResponse:
        """
        Use AI to grade a short-answer or scenario response.
        Returns a validated GradingResponse with score and feedback.
        """
        prompt = f"""You are an expert evaluator and educator.
Grade the following student answer.

Topic: {topic}
Question: {question}
Model Answer / Key Points: {correct_answer}
Student's Answer: {user_answer}

Evaluate the answer on:
- Accuracy and correctness (0-6 points)
- Clarity and understanding demonstrated (0-2 points)
- Completeness (0-2 points)

Return ONLY a JSON object (no markdown, no explanation):
{{
  "score": 7,
  "max_score": 10,
  "feedback": "Detailed, encouraging feedback on the student's answer",
  "corrected_answer": "The ideal complete answer",
  "weak_areas": ["Specific concept or area the student should review"]
}}"""

        data = self._call_json(prompt)
        return GradingResponse(**data)

    def generate_duration_recommendation(
        self,
        goal: Any,
        progress_data: dict,
    ) -> RecommendationResponse:
        """
        Analyze progress and recommend duration adjustments.
        Returns a validated RecommendationResponse.
        """
        prompt = f"""You are an expert learning coach and progress advisor.
Analyze a student's progress and recommend whether to adjust their goal timeline.

Goal: {goal.title}
Original Duration: {goal.duration_days} days
Skill Level: {goal.skill_level}
Hours per day: {goal.daily_hours}

Progress Data:
- Days elapsed: {progress_data.get('days_elapsed', 0)}
- Days remaining: {progress_data.get('days_remaining', 0)}
- Tasks completed: {progress_data.get('completed_tasks', 0)}
- Tasks pending: {progress_data.get('pending_tasks', 0)}
- Task completion rate: {progress_data.get('completion_rate', 0):.1f}%
- Current streak: {progress_data.get('current_streak', 0)} days
- Missed days: {progress_data.get('missed_days', 0)}
- Average test score: {progress_data.get('avg_score', 0):.1f}%
- Tests taken: {progress_data.get('tests_taken', 0)}

Based on this data, provide a recommendation. Choose from:
- "reduce_duration": Student is ahead of schedule
- "keep_same": Student is on track
- "increase_duration": Student is struggling, needs more time
- "pause_recalibrate": Engagement is low, needs a strategy change

Return ONLY a JSON object (no markdown, no explanation):
{{
  "recommendation": "keep_same",
  "suggested_duration_days": {goal.duration_days},
  "reason": "Detailed explanation of why this recommendation is made based on the data",
  "action_steps": [
    "Specific actionable step 1",
    "Specific actionable step 2",
    "Specific actionable step 3"
  ]
}}"""

        data = self._call_json(prompt)
        return RecommendationResponse(**data)


# Lazy singleton — swap AIService class with ClaudeAIService later
# without changing any callers.
_ai_service_instance: Optional[AIService] = None


def _get_ai_service() -> AIService:
    """Return the shared AI service instance (created on first call)."""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    return _ai_service_instance


# Module-level proxy object that delegates to the lazy singleton.
class _AIServiceProxy:
    """Proxy that lazily initializes the AI service on first attribute access."""

    def __getattr__(self, name: str):
        return getattr(_get_ai_service(), name)


ai_service = _AIServiceProxy()
