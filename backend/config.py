"""Environment-based configuration for VeriNexus AI backend."""

import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")


class Settings:
    """Centralized configuration loaded from backend/.env and environment variables."""

    APP_NAME: str = "VeriNexus AI - Multi-Agent Travel Planning System"
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "verinexus_travel")

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite-preview")

    JWT_SECRET: str = os.getenv("JWT_SECRET", "verinexus-dev-jwt-secret-change-me")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = int(os.getenv("JWT_EXPIRE_HOURS", "72"))

    API_TIMEOUT_SECONDS: float = float(os.getenv("API_TIMEOUT_SECONDS", "12"))
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
