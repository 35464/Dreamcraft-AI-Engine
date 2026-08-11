"""
DreamCraft AI - CLI Commands (Typer)
Supports both direct CLI commands and the interactive menu.
"""
from __future__ import annotations

from datetime import date
from typing import Optional

import typer

from app.database import get_db, init_db
from app.services import (
    advisor_service,
    goal_service,
    progress_service,
    roadmap_service,
    task_service,
    test_service,
)
from app.utils.display import (
    console,
    goals_table,
    print_banner,
    print_error,
    print_header,
    print_info,
    print_panel,
    print_progress_dashboard,
    print_recommendation,
    print_separator,
    print_success,
    print_task_card,
    print_warning,
    prompt_choice,
    prompt_float,
    prompt_int,
    prompt_text,
    tasks_table,
)
from app.utils.json_utils import from_json_string

app = typer.Typer(
    name="dreamcraft",
    help="DreamCraft AI — AI-Powered Goal Achievement Assistant",
    add_completion=False,
    no_args_is_help=False,
)


# ─── Helpers ──────────────────────────────────────────────────────────────────


def _ensure_db() -> None:
    """Initialize the database tables on first run."""
    init_db()


def _get_or_register_user():
    """Ensure a user exists; prompt for registration if needed."""
    with get_db() as db:
        user = goal_service.get_default_user(db)
        if user:
            return user.id, user.name

    # Need to register
    console.print()
    print_panel(
        "Welcome to [bold cyan]DreamCraft AI[/bold cyan]! 🎯\n\n"
        "Looks like this is your first time. Let's set up your profile.",
        title="👋 First Time Setup",
    )
    name = prompt_text("Your name:")
    email = prompt_text("Your email:")
    with get_db() as db:
        user = goal_service.get_or_create_user(db, name=name, email=email)
        return user.id, user.name


def _select_goal(user_id: int, prompt_msg: str = "Select a goal") -> Optional[int]:
    """Let user select a goal from their list. Returns goal ID or None."""
    with get_db() as db:
        goals = goal_service.list_goals(db, user_id)

    if not goals:
        print_warning("You have no goals yet. Create one first!")
        return None

    choices = [f"{g.id}: {g.title} [{g.status}]" for g in goals]
    selected = prompt_choice(f"{prompt_msg}:", choices)
    goal_id = int(selected.split(":")[0])
    return goal_id


# ─── Feature: Create Goal ─────────────────────────────────────────────────────


def _create_goal_flow(user_id: int) -> None:
    """Interactive goal creation flow."""
    print_header("🎯 Create New Goal", "Tell us about your goal and we'll build a plan")
    console.print()

    title = prompt_text("Goal title (e.g., Learn Python in 3 months):")
    description = prompt_text("Brief description (optional, press Enter to skip):", required=False)

    category = prompt_choice(
        "Category:",
        ["Learning", "Career", "Health", "Personal", "Other"],
    )
    duration_days = prompt_int("Duration in days (e.g., 90 for 3 months):", min_val=1, max_val=3650)
    daily_hours = prompt_float("Hours available per day (e.g., 2.5):", min_val=0.5, max_val=16.0)
    skill_level = prompt_choice("Current skill level:", ["Beginner", "Intermediate", "Advanced"])

    goal_input = {
        "title": title,
        "description": description or "",
        "category": category,
        "duration_days": duration_days,
        "daily_hours": daily_hours,
        "skill_level": skill_level,
    }

    try:
        with get_db() as db:
            goal, refined = goal_service.create_goal(db, user_id, goal_input)

        console.print()
        print_success(f"Goal created: [bold]{goal.title}[/bold]")

        if refined.notes:
            print_panel(
                f"[bold yellow]AI Coach Notes:[/bold yellow]\n{refined.notes}\n\n"
                f"[dim]Difficulty estimate: {refined.difficulty} | "
                f"Realistic: {'✓ Yes' if refined.realistic else '⚠ Challenging'}[/dim]",
                title="🤖 AI Refinement",
            )

        # Generate roadmap
        console.print()
        generate = prompt_choice("Generate AI roadmap now?", ["Yes", "No"])
        if generate == "Yes":
            _generate_roadmap_flow(goal.id)

        # Generate today's tasks
        console.print()
        gen_tasks = prompt_choice("Generate today's tasks?", ["Yes", "No"])
        if gen_tasks == "Yes":
            _generate_tasks_flow(goal.id)

    except Exception as e:
        print_error(f"Failed to create goal: {e}")


# ─── Feature: Roadmap ─────────────────────────────────────────────────────────


def _generate_roadmap_flow(goal_id: int) -> None:
    """Generate and display roadmap for a goal."""
    try:
        with get_db() as db:
            goal = goal_service.get_goal_by_id(db, goal_id)
            if not goal:
                print_error("Goal not found.")
                return

            roadmap = roadmap_service.generate_and_save_roadmap(db, goal)

        data = from_json_string(roadmap.content_json)
        if not data:
            print_error("Roadmap data is empty.")
            return

        print_header("🗺️  Your Learning Roadmap", goal.title)
        console.print()

        for phase in data.get("phases", []):
            console.print(
                f"[bold cyan]Phase {phase['phase_number']}: {phase['title']}[/bold cyan]"
            )
            console.print(f"  [dim]{phase.get('description', '')}[/dim]")
            console.print()

            for week in phase.get("weeks", []):
                topics = ", ".join(week.get("topics", []))
                console.print(f"  [bold]Week {week['week_number']}:[/bold] {topics}")
                console.print(f"    [green]Milestone:[/green] {week.get('milestone', '')}")
            console.print()

        print_success("Roadmap saved successfully!")

    except Exception as e:
        print_error(f"Failed to generate roadmap: {e}")


# ─── Feature: View Goals ──────────────────────────────────────────────────────


def _view_goals_flow(user_id: int) -> None:
    """Display all goals for the user."""
    with get_db() as db:
        goals = goal_service.list_goals(db, user_id)

    if not goals:
        print_warning("You have no goals yet. Create one to get started!")
        return

    goals_table(goals)

    console.print()
    action = prompt_choice(
        "What would you like to do?",
        ["View roadmap", "View today's tasks", "Back to menu"],
    )
    if action == "View roadmap":
        goal_id = _select_goal(user_id, "Select goal to view roadmap")
        if goal_id:
            _view_roadmap_flow(goal_id)
    elif action == "View today's tasks":
        goal_id = _select_goal(user_id, "Select goal")
        if goal_id:
            _todays_tasks_flow(goal_id)


def _view_roadmap_flow(goal_id: int) -> None:
    """Display roadmap for a goal without regenerating."""
    with get_db() as db:
        roadmap = roadmap_service.get_roadmap(db, goal_id)
        goal = goal_service.get_goal_by_id(db, goal_id)

    if not roadmap:
        print_warning("No roadmap found. Generate one from the goal menu.")
        return

    data = from_json_string(roadmap.content_json)
    if not data:
        print_error("Roadmap data is corrupted.")
        return

    print_header("🗺️  Learning Roadmap", goal.title if goal else "")
    for phase in data.get("phases", []):
        console.print(f"\n[bold cyan]Phase {phase['phase_number']}: {phase['title']}[/bold cyan]")
        console.print(f"[dim]{phase.get('description', '')}[/dim]\n")
        for week in phase.get("weeks", []):
            topics = ", ".join(week.get("topics", []))
            console.print(f"  [bold]Week {week['week_number']}:[/bold] {topics}")
            console.print(f"    [green]✓ Milestone:[/green] {week.get('milestone', '')}")


# ─── Feature: Today's Tasks ───────────────────────────────────────────────────


def _todays_tasks_flow(goal_id: int) -> None:
    """Show and optionally generate today's tasks."""
    with get_db() as db:
        goal = goal_service.get_goal_by_id(db, goal_id)
        if not goal:
            print_error("Goal not found.")
            return

        tasks = task_service.get_tasks_for_date(db, goal_id, date.today())

        if not tasks:
            console.print()
            gen = prompt_choice("No tasks for today yet. Generate them?", ["Yes", "No"])
            if gen == "Yes":
                tasks = task_service.generate_daily_tasks(db, goal)
            else:
                return

    if not tasks:
        print_warning("Could not generate tasks.")
        return

    console.print()
    tasks_table(tasks)

    # Option to view detailed task card
    console.print()
    detail = prompt_choice("View detailed lesson for a task?", ["Yes", "No"])
    if detail == "Yes":
        choices = [f"{i}. {t.title}" for i, t in enumerate(tasks, 1)]
        selected = prompt_choice("Select task:", choices)
        idx = int(selected.split(".")[0]) - 1
        if 0 <= idx < len(tasks):
            print_task_card(tasks[idx], idx + 1)


def _generate_tasks_flow(goal_id: int) -> None:
    """Generate today's tasks for a goal."""
    try:
        with get_db() as db:
            goal = goal_service.get_goal_by_id(db, goal_id)
            if not goal:
                print_error("Goal not found.")
                return
            tasks = task_service.generate_daily_tasks(db, goal)

        print_success(f"Generated {len(tasks)} tasks for today!")
        tasks_table(tasks)
    except Exception as e:
        print_error(f"Failed to generate tasks: {e}")


# ─── Feature: Complete Task ───────────────────────────────────────────────────


def _complete_task_flow(user_id: int) -> None:
    """Let user mark a task as complete."""
    goal_id = _select_goal(user_id, "Select goal")
    if not goal_id:
        return

    with get_db() as db:
        tasks = task_service.get_tasks_for_date(db, goal_id, date.today())
        pending = [t for t in tasks if t.status == "pending"]

    if not pending:
        print_info("No pending tasks for today! Great work 🎉")
        return

    tasks_table(pending, date_label="Today's Pending")

    choices = [f"{i}. {t.title}" for i, t in enumerate(pending, 1)]
    selected = prompt_choice("Select task to complete:", choices)
    idx = int(selected.split(".")[0]) - 1

    if 0 <= idx < len(pending):
        task = pending[idx]
        time_spent = prompt_int(
            f"Minutes spent on this task (estimated: {task.estimated_minutes}):",
            min_val=1,
            max_val=600,
        )
        try:
            with get_db() as db:
                task_service.complete_task(db, task, time_spent)
            print_success(f"Task completed: [bold]{task.title}[/bold] 🔥")

            # Show updated streak
            with get_db() as db:
                streak = task_service.get_streak(db, goal_id)
            console.print(
                f"[bold yellow]🔥 Current Streak: {streak.current_streak} days "
                f"| Longest: {streak.longest_streak} days[/bold yellow]"
            )
        except Exception as e:
            print_error(f"Could not complete task: {e}")


# ─── Feature: Weekly Test ─────────────────────────────────────────────────────


def _generate_test_flow(user_id: int) -> None:
    """Generate a weekly test for the selected goal."""
    goal_id = _select_goal(user_id, "Select goal for weekly test")
    if not goal_id:
        return

    try:
        with get_db() as db:
            goal = goal_service.get_goal_by_id(db, goal_id)
            test = test_service.generate_weekly_test(db, goal)

        data = from_json_string(test.questions_json)
        num_q = len(data.get("questions", [])) if data else 0
        print_success(f"Weekly Test generated with {num_q} questions! (Test ID: {test.id})")
        print_info("Use 'Submit Weekly Test' to answer and get graded.")
    except Exception as e:
        print_error(f"Failed to generate test: {e}")


def _submit_test_flow(user_id: int) -> None:
    """Guide user through answering and submitting a weekly test."""
    goal_id = _select_goal(user_id, "Select goal")
    if not goal_id:
        return

    with get_db() as db:
        test = test_service.get_latest_test(db, goal_id)

    if not test:
        print_warning("No weekly test found. Generate one first.")
        return

    data = from_json_string(test.questions_json)
    if not data:
        print_error("Test data is corrupted.")
        return

    questions = data.get("questions", [])
    if not questions:
        print_warning("This test has no questions.")
        return

    print_header("📝 Weekly Test", f"Week {test.week_number} | {len(questions)} Questions")
    console.print()

    user_answers = []
    type_labels = {
        "mcq": "Multiple Choice",
        "true_false": "True / False",
        "fill_blank": "Fill in the Blank",
        "short_answer": "Short Answer",
        "scenario": "Scenario",
    }

    for i, question in enumerate(questions):
        q_type = question.get("type", "mcq")
        console.print()
        print_separator()
        console.print(
            f"[bold cyan]Q{i + 1} ({type_labels.get(q_type, q_type)}) "
            f"[dim]Topic: {question.get('topic', 'General')}[/dim][/bold cyan]"
        )
        console.print(f"[white]{question.get('question', '')}[/white]")
        console.print()

        options = question.get("options", [])
        if options:
            for opt in options:
                console.print(f"  [dim]{opt}[/dim]")
            console.print()
            answer = prompt_text("Your answer:")
        else:
            answer = prompt_text("Your answer (be detailed):")

        user_answers.append({"question_index": i, "answer": answer})

    # Submit and grade
    console.print()
    print_info("Grading your test...")
    try:
        with get_db() as db:
            submission = test_service.submit_test(db, test, user_answers)

        # Display results
        pct = (submission.score / submission.max_score * 100) if submission.max_score else 0
        console.print()
        print_header("🏆 Test Results", f"Score: {submission.score:.1f} / {submission.max_score:.1f}")
        console.print(f"[bold]{'🌟 Excellent!' if pct >= 80 else '💪 Good effort!' if pct >= 60 else '📚 Keep practicing!'} — {pct:.1f}%[/bold]")

        # Show feedback
        feedback_data = from_json_string(submission.feedback_json) or []
        console.print()
        for item in feedback_data:
            idx = item.get("question_index", 0)
            is_correct = item.get("is_correct")
            console.print(f"[bold]Q{idx + 1}:[/bold] ", end="")
            if is_correct is True:
                console.print("[green]✓ Correct[/green]")
            elif is_correct is False:
                console.print(
                    f"[red]✗ Incorrect[/red] — "
                    f"Correct: [green]{item.get('correct_answer', '')}[/green]"
                )
                if item.get("explanation"):
                    console.print(f"  [dim]{item['explanation']}[/dim]")
            else:
                # AI-graded
                score = item.get("score", 0)
                max_s = item.get("max_score", 10)
                console.print(f"[yellow]AI Graded: {score}/{max_s}[/yellow]")
                if item.get("feedback"):
                    console.print(f"  [dim]{item['feedback']}[/dim]")

        # Weak areas
        all_weak = []
        for item in feedback_data:
            all_weak.extend(item.get("weak_areas", []))
        if all_weak:
            console.print()
            console.print("[bold red]📌 Areas to Review:[/bold red]")
            for area in set(all_weak):
                console.print(f"  • {area}")

    except Exception as e:
        print_error(f"Failed to submit test: {e}")


# ─── Feature: Progress ────────────────────────────────────────────────────────


def _progress_flow(user_id: int) -> None:
    """Display progress dashboard for a selected goal."""
    goal_id = _select_goal(user_id, "Select goal to view progress")
    if not goal_id:
        return

    try:
        with get_db() as db:
            goal = goal_service.get_goal_by_id(db, goal_id)
            stats = progress_service.get_progress(db, goal)

        print_progress_dashboard(stats)
    except Exception as e:
        print_error(f"Failed to load progress: {e}")


# ─── Feature: AI Advisor ──────────────────────────────────────────────────────


def _advisor_flow(user_id: int) -> None:
    """Get AI duration recommendation for a selected goal."""
    goal_id = _select_goal(user_id, "Select goal for AI advice")
    if not goal_id:
        return

    try:
        with get_db() as db:
            goal = goal_service.get_goal_by_id(db, goal_id)
            rec = advisor_service.generate_recommendation(db, goal)

        data = from_json_string(rec.content_json)
        if data:
            print_recommendation(data)
        else:
            print_panel(
                f"[bold]Recommendation:[/bold] {rec.recommendation_type}\n"
                f"[bold]Suggested Duration:[/bold] {rec.suggested_duration_days} days\n\n"
                f"{rec.message}",
                title="🤖 AI Advisor",
            )
    except Exception as e:
        print_error(f"Failed to get AI recommendation: {e}")


# ─── Interactive Menu ─────────────────────────────────────────────────────────


def _interactive_menu(user_id: int, user_name: str) -> None:
    """Main interactive menu loop."""
    while True:
        console.clear()
        print_banner()
        console.print(f"[dim]Welcome back, [bold cyan]{user_name}[/bold cyan]! 👋[/dim]")
        console.print()

        from rich import box
        from rich.table import Table

        menu = Table(
            box=box.ROUNDED,
            border_style="cyan",
            show_header=False,
            padding=(0, 2),
            title="[bold cyan]Main Menu[/bold cyan]",
        )
        menu.add_column("Num", style="bold cyan", width=4)
        menu.add_column("Action", style="white")
        menu.add_column("Description", style="dim")

        items = [
            ("1", "🎯 Create New Goal", "Set a new goal with AI coaching"),
            ("2", "📋 View My Goals", "See all your active goals"),
            ("3", "📝 View Today's Tasks", "See what to work on today"),
            ("4", "✅ Complete a Task", "Mark tasks done & track streak"),
            ("5", "🧪 Generate Weekly Test", "Create a test from this week's work"),
            ("6", "📊 Submit Weekly Test", "Answer questions and get graded"),
            ("7", "📈 View Progress", "Dashboard with stats and insights"),
            ("8", "🤖 Get AI Duration Advice", "AI analyzes your pace and adjusts plan"),
            ("9", "🚪 Exit", "Quit DreamCraft AI"),
        ]
        for num, action, desc in items:
            menu.add_row(num, action, desc)

        console.print(menu)
        console.print()

        choice = console.input("[bold cyan]Enter your choice (1-9):[/bold cyan] ").strip()

        if choice == "1":
            _create_goal_flow(user_id)
        elif choice == "2":
            _view_goals_flow(user_id)
        elif choice == "3":
            goal_id = _select_goal(user_id, "Select goal for today's tasks")
            if goal_id:
                _todays_tasks_flow(goal_id)
        elif choice == "4":
            _complete_task_flow(user_id)
        elif choice == "5":
            _generate_test_flow(user_id)
        elif choice == "6":
            _submit_test_flow(user_id)
        elif choice == "7":
            _progress_flow(user_id)
        elif choice == "8":
            _advisor_flow(user_id)
        elif choice == "9":
            console.print()
            console.print("[bold cyan]Keep going! Every day counts. See you soon! 🚀[/bold cyan]")
            console.print()
            raise typer.Exit()
        else:
            print_warning("Invalid choice. Please enter 1-9.")

        console.print()
        console.input("[dim]Press Enter to continue...[/dim]")


# ─── Typer CLI Commands ───────────────────────────────────────────────────────


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Launch DreamCraft AI interactive menu."""
    if ctx.invoked_subcommand is None:
        _ensure_db()
        user_id, user_name = _get_or_register_user()
        _interactive_menu(user_id, user_name)


@app.command("create-goal")
def cmd_create_goal() -> None:
    """Create a new AI-powered goal."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _create_goal_flow(user_id)


@app.command("goals")
def cmd_goals() -> None:
    """List all your goals."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _view_goals_flow(user_id)


@app.command("today")
def cmd_today() -> None:
    """View and generate today's tasks."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    goal_id = _select_goal(user_id, "Select goal")
    if goal_id:
        _todays_tasks_flow(goal_id)


@app.command("complete-task")
def cmd_complete_task() -> None:
    """Mark a task as complete."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _complete_task_flow(user_id)


@app.command("generate-test")
def cmd_generate_test() -> None:
    """Generate a weekly test."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _generate_test_flow(user_id)


@app.command("submit-test")
def cmd_submit_test() -> None:
    """Submit and grade your weekly test."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _submit_test_flow(user_id)


@app.command("progress")
def cmd_progress() -> None:
    """View your progress dashboard."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _progress_flow(user_id)


@app.command("advisor")
def cmd_advisor() -> None:
    """Get AI-powered duration and strategy advice."""
    _ensure_db()
    user_id, _ = _get_or_register_user()
    _advisor_flow(user_id)
