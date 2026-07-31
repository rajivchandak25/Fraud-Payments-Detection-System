from pathlib import Path
from typing import Literal, Optional

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# ---------------------------------------------------
# Base Directory
# ---------------------------------------------------
# Anchored to this file's location so it resolves correctly
# regardless of the current working directory the process
# was launched from (local venv, Docker, systemd, etc.)

BASE_DIR = Path(__file__).parent


class Settings(BaseSettings):
    """
    Central, typed configuration for the app.

    Every field below can be overridden by an environment variable
    of the same name (case-insensitive) — e.g. setting LOG_LEVEL=DEBUG
    in the environment overrides the default "INFO" without touching
    code. Locally, values can also come from a ".env" file (see
    .env.example); in Docker/AWS, they come from real environment
    variables injected at run time. Real env vars always win over
    the .env file if both are set.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ---------------------------------------------------
    # Environment
    # ---------------------------------------------------
    # Lets the app (and its logs) know which environment it's running
    # in. Not used for branching logic yet, but this is the field
    # you check before ever doing anything environment-specific
    # (e.g. verbose debug logging only in "development").
    environment: Literal["development", "staging", "production"] = "development"

    # ---------------------------------------------------
    # Model
    # ---------------------------------------------------
    # A Path, not a hardcoded string concatenation — and overridable,
    # so that later (e.g. model mounted from S3/EFS at a different
    # path in AWS) you change one env var instead of editing code.
    model_path: Path = BASE_DIR / "best_fraud_model_tuned.pkl"

    # ---------------------------------------------------
    # API metadata
    # ---------------------------------------------------
    app_name: str = "Fraud Detection API"
    api_version: str = "1.0.0"
    api_description: str = (
        "Real-time Fraud Detection API built with "
        "FastAPI and XGBoost."
    )

    # ---------------------------------------------------
    # Logging
    # ---------------------------------------------------
    log_level: str = "INFO"

    # ---------------------------------------------------
    # Secrets
    # ---------------------------------------------------
    # Reserved for the upcoming auth step. SecretStr means this value
    # is masked as '**********' if the settings object is ever printed
    # or logged by accident, instead of leaking the raw key into logs.
    # It is None until an API_KEY env var is actually set — the app
    # does not enforce auth yet, this just wires the plumbing.
    api_key: Optional[SecretStr] = None


# A single, shared instance — imported everywhere else in the app
# so settings are read from the environment exactly once at startup,
# not re-parsed on every request.
settings = Settings()
