"""
DreamCraft AI - run.py
Main entry point. Run this file to launch the app.

Usage:
    python run.py                  # Interactive menu
    python run.py create-goal      # Create a new goal
    python run.py goals            # List all goals
    python run.py today            # View today's tasks
    python run.py complete-task    # Complete a task
    python run.py generate-test    # Generate weekly test
    python run.py submit-test      # Submit test answers
    python run.py progress         # View progress dashboard
    python run.py advisor          # Get AI duration advice
"""
import io
import os
import sys

# ── Windows UTF-8 fix ─────────────────────────────────────────────────────────
# Forces UTF-8 output BEFORE importing Rich or any app code.
# This prevents UnicodeEncodeError on Windows cp1252 terminals.
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    os.environ["PYTHONIOENCODING"] = "utf-8"
# ─────────────────────────────────────────────────────────────────────────────

from app.cli import app  # noqa: E402 — must be after UTF-8 fix

if __name__ == "__main__":
    app()
