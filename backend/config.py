"""
Application configuration.

All settings are loaded from environment variables (via a local .env file).
Nothing here talks to the network or the filesystem except to read .env,
so importing this module is always safe.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env file that sits next to this file (backend/.env)
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    # Groq API
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    GROQ_API_URL: str = "https://api.groq.com/openai/v1/chat/completions"

    # File upload
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
    UPLOAD_DIR: Path = BASE_DIR / "uploads"

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'app.db'}")

    # CORS
    CORS_ORIGINS: list = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,"
    "http://127.0.0.1:5173,"
    "https://paper-explainer-1.onrender.com",
).split(",")

    # Misc
    MIN_EXTRACTED_TEXT_CHARS: int = 200  # below this we assume scanned/empty PDF


settings = Settings()

# Ensure upload directory always exists.
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
