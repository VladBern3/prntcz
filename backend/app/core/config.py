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

    # --- Sessions ---
    session_cookie_name: str = "prnt_session"
    # None = automatic: Secure cookies in production only (local dev runs on plain http).
    cookie_secure: bool | None = None
    guest_session_ttl_days: int = 7
    user_session_ttl_days: int = 30

    # --- Uploads (private storage; S3-compatible adapter later) ---
    storage_dir: str = "var/uploads"
    max_upload_bytes: int = 5 * 1024 * 1024
    max_image_side_px: int = 6000

    @property
    def secure_cookies(self) -> bool:
        return self.cookie_secure if self.cookie_secure is not None else self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
