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

    # Where the assistant sends customers (off-topic, unknown answers, staff handoff).
    # The owner has no support phone yet (PRNT-004); set SUPPORT_PHONE when there is one.
    support_email: str = "info@prnt.cz"
    support_phone: str | None = None

    # --- Sessions ---
    session_cookie_name: str = "prnt_session"
    # None = automatic: Secure cookies in production only (local dev runs on plain http).
    cookie_secure: bool | None = None
    guest_session_ttl_days: int = 7
    user_session_ttl_days: int = 30

    # --- Retention (M8). DEFAULTS, to be confirmed by the owner's privacy review. ---
    chat_retention_days: int = 90  # conversations without activity for this long
    quote_retention_days: int = 365
    feedback_retention_days: int = 365  # contact requests (name, email, phone)
    retention_interval_hours: float = 24.0  # in-app cleanup; 0 = only the CLI command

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

    # Prompt caching (M6): breakpoint after tools+system, automatic one on the message tail.
    llm_prompt_cache: bool = True
    judge_model: str = "claude-haiku-5-5"  # LLM judge for live evals (app/ai/judge.py)
    # Knowledge import (M13): PDF/text -> Q&A draft. Sonnet: good at faithful restructuring,
    # half the price of Opus; a typical 5-10 page document costs a few cents.
    knowledge_import_model: str = "claude-sonnet-5-5"
    knowledge_import_max_tokens: int = 16000
    knowledge_import_timeout_s: float = 300.0

    # --- Chat limits ---
    chat_max_message_chars: int = 2000
    chat_history_messages: int = 20  # most recent messages sent to the model
    chat_max_messages_per_conversation: int = 200
    chat_rate_per_minute: int = 10  # per session
    chat_rate_per_day: int = 200  # per session
    chat_ip_rate_per_minute: int = 30

    # --- Knowledge base / RAG (Qdrant) ---
    knowledge_dir: str = "../knowledge"  # Markdown with front matter; Docker mounts /app/knowledge
    rag_collection: str = "prnt_knowledge_v1"
    # Local ONNX model via fastembed (multilingual: Czech/Russian questions, English documents).
    # "hash-bow-256" = lexical fake for tests. Changing the model rebuilds the collection.
    # Chosen on evals/cases/retrieval_m3.json (ADR 0004): hit@5 1.00, separable threshold.
    embed_model: str = "google/embeddinggemma-300m"
    embed_cache_dir: str = "var/models"
    rag_top_k: int = 5
    # Calibrated for embeddinggemma: answerable top-1 >= 0.316, off-topic <= 0.261.
    rag_min_score: float = 0.29
    rag_timeout_s: float = 3.0
    # Sync knowledge/ into Qdrant in the background on API start (Docker: true; dev: manual).
    knowledge_sync_on_start: bool = False

    # --- Agent tools (M4): bounds for one assistant turn ---
    agent_max_steps: int = 6  # model calls per turn (each may request tools)
    agent_max_tool_calls: int = 10  # tool executions per turn
    agent_turn_timeout_s: float = 90.0  # no new model step starts after this
    agent_tool_timeout_ms: int = 3000  # Postgres statement_timeout inside a tool
    agent_tool_result_chars: int = 4000  # tool output sent back to the model

    # --- MCP server (local stdio, app/mcp). The registered account it acts for; set by the
    # host that launches it (e.g. Claude Desktop config), never by the model.
    mcp_user_email: str | None = None

    # --- Pricing ---
    price_list: str = "demo-2026-12"  # recorded on every quote; DEMO values until the owner's
    quote_ttl_days: int = 30

    # --- Tracing (Langfuse Cloud). Disabled when keys are missing. ---
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_host: str = "https://cloud.langfuse.com"

    @property
    def support_contact(self) -> str:
        """Human contact channels, as the assistant should name them."""
        parts = ['the "Kontakt" form in this app', self.support_email]
        if self.support_phone:
            parts.append(f"phone {self.support_phone}")
        return ", ".join(parts[:-1]) + " or " + parts[-1]

    @property
    def secure_cookies(self) -> bool:
        return self.cookie_secure if self.cookie_secure is not None else self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
