"""Shared dependencies for FastAPI routes."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_env_var(key: str, default: Optional[str] = None) -> str:
    """Get environment variable with optional default."""
    value = os.getenv(key, default)
    if value is None:
        raise ValueError(f"Environment variable {key} is required")
    return value


def get_google_service_account_file() -> Path:
    """Get path to Google service account JSON file."""
    path_str = get_env_var("GOOGLE_SERVICE_ACCOUNT_FILE")
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"Service account file not found: {path}")
    return path


def get_target_calendar_id() -> str:
    """Get target calendar ID from environment."""
    return get_env_var("TARGET_CALENDAR_ID")


def get_default_timezone() -> str:
    """Get default timezone from environment."""
    return get_env_var("DEFAULT_TIMEZONE", "America/New_York")

