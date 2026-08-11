"""
DreamCraft AI - Configuration Module
Loads settings from .env file using python-dotenv.
"""
import os


from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    # AI Provider selection ('gemini' or 'groq')
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini").lower()

    # Gemini AI settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    # Groq AI settings
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///dreamcraft.db")

    # App settings
    APP_NAME: str = "DreamCraft AI"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "AI-Powered Goal Achievement Assistant"

    # Task settings
    MIN_TASKS_PER_DAY: int = 3
    MAX_TASKS_PER_DAY: int = 5

    # Advisor settings
    ADVISOR_INTERVAL_DAYS: int = 14
    TEST_INTERVAL_DAYS: int = 7

    def validate_api_key(self) -> None:
        """Raise an error if the selected API provider's key is missing."""
        if self.AI_PROVIDER == "groq":
            if not self.GROQ_API_KEY or self.GROQ_API_KEY == "your_groq_api_key_here":
                raise ValueError(
                    "\n[ERROR] GROQ_API_KEY is missing or not configured!\n"
                    "Please:\n"
                    "  1. Open your .env file\n"
                    "  2. Get a free API key from https://console.groq.com/\n"
                    "  3. Add it: GROQ_API_KEY=your_key_here\n"
                )
        else:
            if not self.GEMINI_API_KEY or self.GEMINI_API_KEY == "your_gemini_api_key_here":
                raise ValueError(
                    "\n[ERROR] GEMINI_API_KEY is missing or not configured!\n"
                    "Please:\n"
                    "  1. Copy .env.example to .env\n"
                    "  2. Get a free API key from https://aistudio.google.com/app/apikey\n"
                    "  3. Add it to your .env file: GEMINI_API_KEY=your_key_here\n"
                )


settings = Settings()
