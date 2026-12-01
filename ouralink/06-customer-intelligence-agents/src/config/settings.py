from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql+psycopg://pip_user:pip_password@localhost:5433/pip_db"

    # LLM
    llm_model: str = "openai/gpt-4o-mini"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    anthropic_api_key: str | None = None
    langsmith_api_key: str | None = None
    langsmith_tracing: bool = False

    # Connectors
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_user_agent: str = "ouralink-pip/0.1"

    # API auth
    api_auth_token: str = "change-me-to-a-long-random-value"

    # Report email delivery — Gmail SMTP + an app password by default, but any SMTP
    # provider works (see docs/deployment-guide.md for the Gmail app-password setup).
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    report_recipient_email: str | None = None

    # App
    environment: str = "local"
    log_level: str = "INFO"
    api_base_url: str = "http://localhost:8000"
    port: int = 8000


@lru_cache
def get_settings() -> Settings:
    """Lazily construct settings on first use, not at import time.

    Keeps module import safe even when env vars/secrets aren't set yet (e.g. during
    `alembic` autogenerate, or when a worker starts before secrets are injected).
    """
    return Settings()
