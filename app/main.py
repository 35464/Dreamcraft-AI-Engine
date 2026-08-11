"""
DreamCraft AI - Main Application Entry
Initializes the database and launches the CLI.
"""
from app.cli import app
from app.database import init_db


def main() -> None:
    """Application entry point."""
    init_db()
    app()


if __name__ == "__main__":
    main()
