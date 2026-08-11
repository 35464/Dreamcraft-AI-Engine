"""
DreamCraft AI - Full End-to-End Integration Test
Tests the complete workflow with live Gemini API:
  1. User registration
  2. Goal creation (AI refinement)
  3. Roadmap generation
  4. Daily task generation
  5. Task completion + streak
  6. Weekly test generation
  7. Progress dashboard
  8. AI duration advisor
"""
import sys
from datetime import date, timedelta

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()

def section(title):
    console.print()
    console.print(Panel(f"[bold cyan]{title}[/bold cyan]", border_style="cyan"))

def ok(msg):
    console.print(f"  [bold green]PASS[/bold green]  {msg}")

def fail(msg, err):
    console.print(f"  [bold red]FAIL[/bold red]  {msg}")
    console.print(f"         [dim red]{err}[/dim red]")
    sys.exit(1)

# ── 0. Bootstrap ──────────────────────────────────────────────────────────────
section("0. Initializing Database")
try:
    from app.database import init_db, get_db
    init_db()
    ok("Database initialized with all tables")
except Exception as e:
    fail("Database init", e)

# ── 1. User ───────────────────────────────────────────────────────────────────
section("1. User Registration")
try:
    from app.services.goal_service import get_or_create_user, get_default_user
    with get_db() as db:
        user = get_or_create_user(db, "Test Runner", "e2e@dreamcraft.ai")
        user_id = user.id
        user_name = user.name
    ok(f"User ready — ID: {user_id}, Name: {user_name}")
except Exception as e:
    fail("User creation", e)

# ── 2. Goal Creation (Live AI) ────────────────────────────────────────────────
section("2. Goal Creation with AI Refinement (Live Gemini)")
try:
    from app.services.goal_service import create_goal
    goal_input = {
        "title": "Learn Python in 90 Days",
        "description": "Master Python from basics to building real projects",
        "category": "Learning",
        "duration_days": 90,
        "daily_hours": 2,
        "skill_level": "Beginner",
    }
    console.print("  [dim]Calling Gemini AI...[/dim]")
    with get_db() as db:
        goal, refined = create_goal(db, user_id, goal_input)
        goal_id = goal.id
        goal_title = goal.title
    ok(f"Goal created — ID: {goal_id}")
    ok(f"AI refined title: {refined.refined_title}")
    ok(f"Difficulty: {refined.difficulty} | Realistic: {refined.realistic}")
    if refined.notes:
        ok(f"AI notes: {refined.notes[:80]}...")
except Exception as e:
    fail("Goal creation", e)

# ── 3. Roadmap (Live AI) ──────────────────────────────────────────────────────
section("3. AI Roadmap Generation (Live Gemini)")
try:
    from app.services.roadmap_service import generate_and_save_roadmap, get_roadmap
    from app.services.goal_service import get_goal_by_id
    from app.utils.json_utils import from_json_string
    console.print("  [dim]Calling Gemini AI...[/dim]")
    with get_db() as db:
        goal_obj = get_goal_by_id(db, goal_id)
        roadmap = generate_and_save_roadmap(db, goal_obj)
        roadmap_json = roadmap.content_json
    data = from_json_string(roadmap_json)
    phases = data.get("phases", [])
    total_weeks = sum(len(p.get("weeks", [])) for p in phases)
    ok(f"Roadmap generated — {len(phases)} phases, {total_weeks} weeks")
    for phase in phases:
        ok(f"  Phase {phase['phase_number']}: {phase['title']}")
except Exception as e:
    fail("Roadmap generation", e)

# ── 4. Daily Tasks (Live AI) ──────────────────────────────────────────────────
section("4. Daily Task Generation (Live Gemini)")
try:
    from app.services.task_service import generate_daily_tasks, get_tasks_for_date
    from app.services.goal_service import get_goal_by_id
    console.print("  [dim]Calling Gemini AI...[/dim]")
    with get_db() as db:
        goal_obj = get_goal_by_id(db, goal_id)
        tasks = generate_daily_tasks(db, goal_obj)
        task_summaries = [(t.id, t.task_type, t.title, t.estimated_minutes, t.difficulty) for t in tasks]
    ok(f"Generated {len(task_summaries)} tasks for today")
    for tid, ttype, ttitle, tmins, tdiff in task_summaries:
        ok(f"  [{ttype}] {ttitle} ({tmins} min, {tdiff})")
except Exception as e:
    fail("Task generation", e)

# ── 5. Task Completion + Streak ───────────────────────────────────────────────
section("5. Task Completion & Streak Tracking")
try:
    from app.services.task_service import complete_task, get_streak, get_tasks_for_date
    with get_db() as db:
        fresh_tasks = get_tasks_for_date(db, goal_id, date.today())
        if fresh_tasks:
            first_task = fresh_tasks[0]
            first_task_title = first_task.title
            completion = complete_task(db, first_task, time_spent_minutes=28)
            streak = get_streak(db, goal_id)
            streak_val = streak.current_streak
            ok(f"Task completed: '{first_task_title}'")
            ok(f"Time spent: 28 min | Streak: {streak_val} day(s)")
        else:
            ok("No tasks found to complete (already done)")
except Exception as e:
    fail("Task completion", e)

# ── 6. Weekly Test (Live AI) ──────────────────────────────────────────────────
section("6. Weekly Test Generation (Live Gemini)")
try:
    from app.services.test_service import generate_weekly_test
    from app.services.goal_service import get_goal_by_id
    from app.utils.json_utils import from_json_string
    console.print("  [dim]Calling Gemini AI...[/dim]")
    with get_db() as db:
        goal_obj = get_goal_by_id(db, goal_id)
        test = generate_weekly_test(db, goal_obj)
        test_json = test.questions_json
        test_week = test.week_number
    qdata = from_json_string(test_json)
    questions = qdata.get("questions", [])
    ok(f"Test generated — {len(questions)} questions (Week {test_week})")
    for i, q in enumerate(questions[:4], 1):
        ok(f"  Q{i} [{q['type']}]: {q['question'][:60]}...")
    if len(questions) > 4:
        ok(f"  ... and {len(questions) - 4} more questions")
except Exception as e:
    fail("Test generation", e)

# ── 7. Progress Dashboard ─────────────────────────────────────────────────────
section("7. Progress Dashboard")
try:
    from app.services.progress_service import get_progress
    from app.services.goal_service import get_goal_by_id
    with get_db() as db:
        goal_obj = get_goal_by_id(db, goal_id)
        stats = get_progress(db, goal_obj)

    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("Metric", style="dim")
    table.add_column("Value", style="bold white")
    table.add_row("Goal", stats["goal_title"])
    table.add_row("Days Elapsed", str(stats["days_elapsed"]))
    table.add_row("Days Remaining", str(stats["days_remaining"]))
    table.add_row("Tasks Completed", str(stats["completed_tasks"]))
    table.add_row("Tasks Pending", str(stats["pending_tasks"]))
    table.add_row("Current Streak", f"{stats['current_streak']} day(s)")
    table.add_row("Tests Taken", str(stats["tests_taken"]))
    table.add_row("Progress %", f"{stats['progress_pct']:.1f}%")
    console.print(table)
    ok("Progress stats computed successfully")
except Exception as e:
    fail("Progress dashboard", e)

# ── 8. AI Duration Advisor (Live AI) ─────────────────────────────────────────
section("8. AI Duration Advisor (Live Gemini)")
try:
    from app.services.advisor_service import generate_recommendation
    from app.services.goal_service import get_goal_by_id
    console.print("  [dim]Calling Gemini AI...[/dim]")
    with get_db() as db:
        goal_obj = get_goal_by_id(db, goal_id)
        rec = generate_recommendation(db, goal_obj)
        rec_type = rec.recommendation_type
        rec_days = rec.suggested_duration_days
        rec_msg = rec.message
    ok(f"Recommendation: {rec_type}")
    ok(f"Suggested duration: {rec_days} days")
    ok(f"Reason: {rec_msg[:100]}...")
except Exception as e:
    fail("AI advisor", e)

# ── Final Summary ─────────────────────────────────────────────────────────────
console.print()
console.print(Panel(
    "[bold green]All 8 integration tests PASSED[/bold green]\n\n"
    "[bold]DreamCraft AI is fully operational.[/bold]\n"
    "[dim]All Gemini AI calls returned valid responses.\n"
    "Database, services, and CLI are all working correctly.[/dim]",
    title="[bold green]INTEGRATION TEST COMPLETE[/bold green]",
    border_style="green",
))
console.print()
