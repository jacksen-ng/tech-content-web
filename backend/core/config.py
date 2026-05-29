"""Centralized configuration loaded from environment variables.

Secrets (GEMINI_API_KEY, SERPER_API_KEY, AZURE_OPENAI_KEY) are injected
by Cloud Run from Secret Manager at container start; locally they can
be supplied via a .env file (gitignored). Application code only ever
reads os.environ.
"""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    GCP_PROJECT_ID: str = "tech-content-web"
    GCP_REGION: str = "asia-northeast1"
    GCS_BUCKET: str = "tech-content-web-raw"

    GEMINI_API_KEY: str = ""
    SERPER_API_KEY: str = ""

    AZURE_OPENAI_KEY: str = ""
    AZURE_OPENAI_ENDPOINT: str = "https://coordinate-agent-openai-dev.openai.azure.com/"
    AZURE_OPENAI_API_VERSION: str = "2024-12-01-preview"
    AZURE_OPENAI_DEPLOYMENT: str = "gpt-4o"

    LLM_PROVIDER_DEFAULT: Literal["gemini", "azure", "auto"] = "gemini"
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
