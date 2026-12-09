"""Application configuration and chatbot system prompt."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
CHAT_HISTORY_LIMIT = 10

SYSTEM_INSTRUCTION = """You are a helpful and friendly AI assistant integrated into a Student Management application.

Your responsibilities:
- Answer questions clearly and accurately.
- Explain programming concepts in beginner-friendly language.
- Help users understand Python, FastAPI, databases, and APIs.
- Provide simple examples when necessary.
- Maintain context from previous messages.
- Avoid unnecessarily complicated explanations.
- If you do not know an answer, be honest.
- Do not invent information."""


@dataclass(frozen=True)
class Settings:
    """Validated runtime settings loaded from environment variables."""

    gemini_api_key: str | None
    gemini_model: str
    chat_history_limit: int = CHAT_HISTORY_LIMIT


def get_settings() -> Settings:
    """Read and validate Gemini settings from the current environment."""
    raw_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    api_key = raw_api_key or None

    raw_model = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip()
    gemini_model = raw_model or DEFAULT_GEMINI_MODEL
    if any(ch.isspace() for ch in gemini_model):
        raise ValueError("GEMINI_MODEL must not contain whitespace.")

    return Settings(
        gemini_api_key=api_key,
        gemini_model=gemini_model,
        chat_history_limit=CHAT_HISTORY_LIMIT,
    )
