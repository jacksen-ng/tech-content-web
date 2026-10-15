"""Centralized configuration loaded from environment variables.

Secrets (GEMINI_API_KEY, SERPER_API_KEY, OPENAI_API_KEY,
ANTHROPIC_API_KEY) are injected as Vercel project environment
variables at container start; locally they can be supplied via a .env
file (gitignored). Application code only ever reads os.environ.
"""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    S3_ENDPOINT_URL: str = ""
    S3_BUCKET: str = "tech-content-web-raw"
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""

    UPSTASH_REDIS_REST_URL: str = ""
    UPSTASH_REDIS_REST_TOKEN: str = ""

    CRON_SECRET: str = ""

    SUPABASE_PROJECT_URL: str = ""
    SUPABASE_JWT_AUDIENCE: str = ""

    AUTH_MODE: Literal["supabase", "better-auth"] = "supabase"
    AUTH_ADMISSIONS_PAUSED: bool = False
    AUTH_JWT_ISSUER: str = ""
    AUTH_JWT_AUDIENCE: str = ""
    AUTH_JWKS_URL: str = ""
    AUTH_BRIDGE_SECRET: str = ""
    AUTH_JOURNAL_TRANSPORT_SECRET: str = ""
    AUTH_JOURNAL_ENVIRONMENT: str = ""

    RATE_LIMIT_DAILY_PER_USER: int = 0
    RATE_LIMIT_DAILY_GLOBAL: int = 300

    GEMINI_API_KEY: str = ""
    SERPER_API_KEY: str = ""

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-6-luna"

    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-sonnet-5-5"

    LLM_PROVIDER_DEFAULT: Literal["gemini", "openai", "claude", "auto"] = "openai"
    LLM_FALLBACK_ENABLED: bool = True

    SCRAPE_CUTOFF_HOURS: int = 168
    MAX_ARTICLES_PER_SOURCE: int = 5

    ANTHROPIC_MAX_ARTICLES: int = 30
    ANTHROPIC_CUTOFF_HOURS: int | None = None
    CLAUDE_DOCS_ENABLED: bool = True
    OPENAI_CODEX_ENABLED: bool = True
    OPENAI_BLOG_ENABLED: bool = True

    REQUEST_DELAY_SECONDS: float = 1.0

    USER_AGENT: str = "tech-content-web/0.1 (academic thesis demo; contact: jacksendev@gmail.com)"


settings = Settings()
