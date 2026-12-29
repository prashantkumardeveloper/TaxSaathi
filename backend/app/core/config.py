"""Application settings loaded from environment variables with safe local defaults."""

from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_UPLOAD_DIR = BASE_DIR / "uploads"
DEFAULT_SQLITE_PATH = BASE_DIR / "taxsaathi.db"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TaxSaathi API"
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")

    # Security & JWT
    secret_key: str = Field(
        default="dev-only-change-in-production-taxsaathi-secret-key",
        alias="SECRET_KEY",
    )
    access_token_expire_minutes: int = Field(default=60 * 24, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    # Database: PostgreSQL in production, automatic SQLite fallback for local dev
    database_url: str = Field(
        default=f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}",
        alias="DATABASE_URL",
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        url = (value or "").strip()
        if not url:
            return f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}"
        if url.startswith("postgres://"):
            return "postgresql+psycopg2://" + url[len("postgres://") :]
        if url.startswith("postgresql://"):
            return "postgresql+psycopg2://" + url[len("postgresql://") :]
        return url

    # CORS
    cors_origins_raw: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="CORS_ORIGINS",
    )

    # Uploads & Privacy
    upload_dir: str = Field(default=str(DEFAULT_UPLOAD_DIR), alias="UPLOAD_DIR")
    max_upload_size_mb: int = Field(default=10, alias="MAX_UPLOAD_SIZE_MB")
    upload_expiry_hours: int = Field(default=24, alias="UPLOAD_EXPIRY_HOURS")

    # Configurable AI provider (Demo mode works without any API key)
    ai_provider: str = Field(default="demo", alias="AI_PROVIDER")  # demo | openai | gemini
    ai_api_key: str = Field(default="", alias="AI_API_KEY")
    ai_model: str = Field(default="gpt-4o-mini", alias="AI_MODEL")
    ai_base_url: str = Field(default="https://api.openai.com/v1", alias="AI_BASE_URL")

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins_raw.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
