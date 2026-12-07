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

    # --- LLM (prnter assistant) ---
    # "fake" = deterministic offline stand-in for local demos/e2e; refused in production.
    llm_provider: Literal["anthropic", "fake"] = "anthropic"
    # None = let the SDK resolve credentials (ANTHROPIC_API_KEY env or `ant auth login` profile).
    anthropic_api_key: SecretStr | None = None
    llm_model: str = "claude-opus-5-5"
    llm_effort: Literal["low", "medium", "high", "xhigh", "max"] = "low"  # chat: short answers
    llm_max_tokens: int = 4096
    llm_timeout_s: float = 60.0
    # Server-side refusal fallbacks (beta): on a policy decline the API continues on another model.
    llm_fallbacks: bool = True
    # USD per 1M tokens (input, output, cache read) for trace cost estimates. Keep in sync with
    # the published pricing; billing is the source of truth.
    llm_prices: dict[str, tuple[float, float, float]] = {
        "claude-opus-5-5": (4.0, 20.0, 0.20),
        "claude-sonnet-5-5": (2.0, 10.0, 0.10),
        "claude-haiku-5-5": (0.10, 0.50, 0.01),
    }

    # --- Chat limits ---
    chat_max_message_chars: int = 2000
    chat_history_messages: int = 20  # most recent messages sent to the model
    chat_max_messages_per_conversation: int = 200
    chat_rate_per_minute: int = 10  # per session
    chat_rate_per_day: int = 200  # per session
    chat_ip_rate_per_minute: int = 30

    # --- Tracing (Langfuse Cloud). Disabled when keys are missing. ---
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_host: str = "https://cloud.langfuse.com"

    @property
    def secure_cookies(self) -> bool:
        return self.cookie_secure if self.cookie_secure is not None else self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
