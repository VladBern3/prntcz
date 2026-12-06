"""Application settings, loaded from environment variables / .env.

Never hardcode secrets here; defaults are for local development only.
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["local", "test", "production"] = "local"
    app_version: str = "0.1.0"

    # Local-dev default; production must override via environment.
    database_url: SecretStr = SecretStr("postgresql+psycopg://prnt:prnt@127.0.0.1:5432/prnt")

    qdrant_url: str = "http://127.0.0.1:6333"
    qdrant_api_key: SecretStr | None = None
    health_check_timeout_s: float = 2.0

    # JSON list in env, e.g. CORS_ORIGINS='["http://localhost:5173"]'
    cors_origins: list[str] = ["http://localhost:5173"]

    # Shown by the assistant for off-topic questions (configured in M3).
    support_phone: str = "+420 000 000 000"


@lru_cache
def get_settings() -> Settings:
    return Settings()
