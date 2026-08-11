"""
DreamCraft AI - Display Utilities
Rich-powered terminal display helpers for a beautiful console UI.
"""
from typing import Any, Optional

from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

# ─── Custom theme ────────────────────────────────────────────────────────────
DREAMCRAFT_THEME = Theme(
    {
        "primary": "bold cyan",
        "secondary": "bold magenta",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "info": "dim white",
        "header": "bold white on dark_blue",
        "task.learn": "cyan",
        "task.practice": "green",
        "task.review": "yellow",
        "task.project": "magenta",
        "task.quiz": "red",
        "status.pending": "yellow",
        "status.complete": "green",
        "status.active": "cyan",
        "difficulty.beginner": "green",
        "difficulty.intermediate": "yellow",
        "difficulty.advanced": "red",
    }
)

console = Console(theme=DREAMCRAFT_THEME, highlight=False)

# ─── Brand banner ─────────────────────────────────────────────────────────────

BANNER = r"""
[bold cyan]
  ____                            _____            __  _        ___   _    ___
 |  _ \ _ __  ___  __ _ _ __ _  / ____| _ __  ___ \ \/ /|  | / _ \ / \  |_ _|
 | | | | '__/ _ \/ _` | '_ (_)| |    | '__/ _ \ >  < |  || | | | / _ \  | |
 | |_| | | |  __/ (_| | | | |  | |___| | |  __// . \|  || |_| |/ ___ \ | |
 |____/|_|  \___|\__,_|_| |_|   \____|_|  \___/_/ \_\___| \___/_/   \_|___|
[/bold cyan]
[bold magenta]          ** AI-Powered Goal Achievement Assistant **[/bold magenta]
"""


def print_banner() -> None:
    """Print the DreamCraft AI ASCII art banner."""
    console.print(BANNER)


def print_header(title: str, subtitle: str = "") -> None:
    """Print a styled section header."""
    content = f"[bold white]{title}[/bold white]"
    if subtitle:
        content += f"\n[dim]{subtitle}[/dim]"
    console.print(
        Panel(
            Align.center(content),
            border_style="cyan",
            padding=(1, 4),
        )
    )


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[success]✓ {message}[/success]")


def print_error(message: str) -> None:
    """Print an error message."""
    console.print(f"[error]✗ {message}[/error]")


def print_warning(message: str) -> None:
    """Print a warning message."""
    console.print(f"[warning]⚠ {message}[/warning]")


def print_info(message: str) -> None:
    """Print an informational message."""
    console.print(f"[info]ℹ {message}[/info]")


def print_panel(content: str, title: str = "", style: str = "cyan") -> None:
    """Print content in a styled Rich panel."""
    console.print(
        Panel(content, title=title, border_style=style, padding=(1, 2))
    )


def print_separator() -> None:
    """Print a horizontal separator line."""
    console.print("[dim]" + "─" * 70 + "[/dim]")


def goals_table(goals: list) -> None:
    """Display a table of goals."""
    table = Table(
        title="📋 My Goals",
        box=box.ROUNDED,
        border_style="cyan",
        show_lines=True,
    )
    table.add_column("#", style="dim", width=4)
    table.add_column("Goal", style="bold white", min_width=25)
    table.add_column("Category", style="cyan")
    table.add_column("Duration", style="magenta")
    table.add_column("Skill Level", style="yellow")
    table.add_column("Status", style="green")
    table.add_column("Progress", style="blue")

    for i, goal in enumerate(goals, 1):
        from app.utils.date_utils import completion_percentage, format_duration
        pct = completion_percentage(goal)
        status_style = {
            "active": "[cyan]● Active[/cyan]",
            "completed": "[green]✓ Done[/green]",
            "paused": "[yellow]⏸ Paused[/yellow]",
        }.get(goal.status, goal.status)

        table.add_row(
            str(i),
            goal.title,
            goal.category,
            format_duration(goal.duration_days),
            goal.skill_level,
            status_style,
            f"{pct:.0f}%",
        )

    console.print(table)


def tasks_table(tasks: list, date_label: str = "Today") -> None:
    """Display a table of daily tasks."""
    table = Table(
        title=f"📝 {date_label}'s Tasks",
        box=box.ROUNDED,
        border_style="cyan",
        show_lines=True,
    )
    table.add_column("#", style="dim", width=4)
    table.add_column("Task", style="bold white", min_width=30)
    table.add_column("Type", style="cyan")
    table.add_column("Time", style="magenta")
    table.add_column("Difficulty", style="yellow")
    table.add_column("Status", style="green")

    type_icons = {
        "Learn": "📚",
        "Practice": "💻",
        "Review": "🔄",
        "Project": "🚀",
        "Quiz": "❓",
    }
    status_icons = {
        "pending": "[yellow]○ Pending[/yellow]",
        "complete": "[green]✓ Done[/green]",
    }

    for i, task in enumerate(tasks, 1):
        icon = type_icons.get(task.task_type, "•")
        table.add_row(
            str(i),
            f"{icon} {task.title}",
            task.task_type,
            f"{task.estimated_minutes} min",
            task.difficulty,
            status_icons.get(task.status, task.status),
        )

    console.print(table)


def print_task_card(task: Any, task_number: int) -> None:
    """Print a detailed card for a single task."""
    from app.utils.json_utils import from_json_string

    content_data = from_json_string(task.content_json) if task.content_json else {}
    lesson = content_data.get("lesson", {}) if content_data else {}

    lines = []
    lines.append(f"[bold cyan]Task #{task_number}: {task.title}[/bold cyan]")
    lines.append(f"[dim]Type:[/dim] {task.task_type}  |  "
                 f"[dim]Duration:[/dim] {task.estimated_minutes} min  |  "
                 f"[dim]Difficulty:[/dim] {task.difficulty}")
    lines.append("")

    if lesson.get("introduction"):
        lines.append("[bold yellow]📖 Introduction[/bold yellow]")
        lines.append(lesson["introduction"])
        lines.append("")

    if lesson.get("core_explanation"):
        lines.append("[bold yellow]🎯 Core Explanation[/bold yellow]")
        lines.append(lesson["core_explanation"])
        lines.append("")

    if lesson.get("real_world_analogy"):
        lines.append("[bold yellow]🌍 Real-World Analogy[/bold yellow]")
        lines.append(lesson["real_world_analogy"])
        lines.append("")

    if lesson.get("step_by_step"):
        lines.append("[bold yellow]📋 Step-by-Step[/bold yellow]")
        for j, step in enumerate(lesson["step_by_step"], 1):
            lines.append(f"  {j}. {step}")
        lines.append("")

    if lesson.get("common_mistakes"):
        lines.append("[bold red]⚠ Common Mistakes[/bold red]")
        for mistake in lesson["common_mistakes"]:
            lines.append(f"  • {mistake}")
        lines.append("")

    if lesson.get("practice_exercise"):
        lines.append("[bold green]💡 Practice Exercise[/bold green]")
        lines.append(lesson["practice_exercise"])
        lines.append("")

    key_takeaways = content_data.get("key_takeaways", []) if content_data else []
    if key_takeaways:
        lines.append("[bold magenta]🔑 Key Takeaways[/bold magenta]")
        for kt in key_takeaways:
            lines.append(f"  ✦ {kt}")

    console.print(Panel("\n".join(lines), border_style="cyan", padding=(1, 2)))


def print_progress_dashboard(stats: dict) -> None:
    """Display a comprehensive progress dashboard."""
    console.print()
    print_header("📊 Progress Dashboard", stats.get("goal_title", ""))
    console.print()

    # Stats table
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("Metric", style="dim")
    table.add_column("Value", style="bold white")

    table.add_row("📅 Days Elapsed", str(stats.get("days_elapsed", 0)))
    table.add_row("📆 Days Remaining", str(stats.get("days_remaining", 0)))
    table.add_row("✅ Tasks Completed", str(stats.get("completed_tasks", 0)))
    table.add_row("⏳ Tasks Pending", str(stats.get("pending_tasks", 0)))
    table.add_row("🔥 Current Streak", f"{stats.get('current_streak', 0)} days")
    table.add_row("🏆 Longest Streak", f"{stats.get('longest_streak', 0)} days")
    table.add_row("🧪 Tests Taken", str(stats.get("tests_taken", 0)))
    table.add_row("📈 Avg Test Score", f"{stats.get('avg_score', 0):.1f}%")
    console.print(table)

    # Progress bar
    pct = stats.get("progress_pct", 0.0)
    console.print()
    console.print(f"[bold]Overall Progress:[/bold] {pct:.1f}%")
    with Progress(
        TextColumn("[bold cyan]Goal:[/bold cyan]"),
        BarColumn(bar_width=50, complete_style="green", finished_style="green"),
        TextColumn("[bold]{task.percentage:.0f}%[/bold]"),
        console=console,
        transient=False,
    ) as progress:
        task_id = progress.add_task("", total=100)
        progress.update(task_id, completed=pct)

    # Weak areas
    if stats.get("weak_topics"):
        console.print()
        console.print("[bold red]⚠ Topics Needing Attention:[/bold red]")
        for topic in stats["weak_topics"]:
            console.print(f"  • {topic}")

    # Mastered topics
    if stats.get("mastered_topics"):
        console.print()
        console.print("[bold green]✓ Mastered Topics:[/bold green]")
        for topic in stats["mastered_topics"]:
            console.print(f"  ✦ {topic}")


def print_recommendation(rec: dict) -> None:
    """Display an AI recommendation panel."""
    rec_type = rec.get("recommendation", "keep_same")
    icons = {
        "reduce_duration": "⚡",
        "keep_same": "✅",
        "increase_duration": "📈",
        "pause_recalibrate": "⏸",
    }
    colors = {
        "reduce_duration": "green",
        "keep_same": "cyan",
        "increase_duration": "yellow",
        "pause_recalibrate": "red",
    }
    icon = icons.get(rec_type, "•")
    color = colors.get(rec_type, "cyan")

    lines = []
    lines.append(f"[bold {color}]{icon} Recommendation: {rec_type.replace('_', ' ').title()}[/bold {color}]")
    lines.append("")
    lines.append(f"[bold]Suggested Duration:[/bold] {rec.get('suggested_duration_days', '?')} days")
    lines.append("")
    lines.append(f"[bold yellow]Reason:[/bold yellow]")
    lines.append(rec.get("reason", ""))

    steps = rec.get("action_steps", [])
    if steps:
        lines.append("")
        lines.append("[bold green]Action Steps:[/bold green]")
        for step in steps:
            lines.append(f"  → {step}")

    console.print(Panel("\n".join(lines), title="🤖 AI Duration Advisor", border_style=color))


def get_spinner(description: str = "Thinking...") -> Progress:
    """Return a Rich spinner progress for async operations."""
    return Progress(
        SpinnerColumn(spinner_name="dots", style="cyan"),
        TextColumn(f"[cyan]{description}[/cyan]"),
        console=console,
        transient=True,
    )


def prompt_choice(prompt: str, choices: list[str]) -> str:
    """Prompt the user to choose from a numbered list."""
    console.print()
    for i, choice in enumerate(choices, 1):
        console.print(f"  [cyan]{i}.[/cyan] {choice}")
    console.print()

    while True:
        raw = console.input(f"[bold cyan]{prompt}[/bold cyan] ").strip()
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(choices):
                return choices[idx]
        # Also allow typing the value directly
        if raw in choices:
            return raw
        console.print(f"[error]Please enter a number between 1 and {len(choices)}[/error]")


def prompt_text(prompt: str, required: bool = True) -> str:
    """Prompt the user for free-text input."""
    while True:
        value = console.input(f"[bold cyan]{prompt}[/bold cyan] ").strip()
        if value or not required:
            return value
        console.print("[error]This field is required.[/error]")


def prompt_int(prompt: str, min_val: int = 1, max_val: int = 9999) -> int:
    """Prompt the user for an integer within a range."""
    while True:
        raw = console.input(f"[bold cyan]{prompt}[/bold cyan] ").strip()
        if raw.isdigit():
            val = int(raw)
            if min_val <= val <= max_val:
                return val
        console.print(f"[error]Please enter a number between {min_val} and {max_val}[/error]")


def prompt_float(prompt: str, min_val: float = 0.5, max_val: float = 24.0) -> float:
    """Prompt the user for a float within a range."""
    while True:
        raw = console.input(f"[bold cyan]{prompt}[/bold cyan] ").strip()
        try:
            val = float(raw)
            if min_val <= val <= max_val:
                return val
        except ValueError:
            pass
        console.print(f"[error]Please enter a number between {min_val} and {max_val}[/error]")
