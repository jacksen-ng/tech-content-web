"""Centralized configuration loaded from environment variables.

Secrets (GEMINI_API_KEY, SERPER_API_KEY) are injected by Cloud Run from
Secret Manager at container start; locally they can be supplied via a .env
file (gitignored). Application code only ever reads os.environ.
"""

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

    SCRAPE_CUTOFF_HOURS: int = 168
    MAX_ARTICLES_PER_SOURCE: int = 5
    USER_AGENT: str = "Mozilla/5.0 (compatible; TechContentWebBot/1.0)"


settings = Settings()
