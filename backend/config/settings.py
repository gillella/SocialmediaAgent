"""Application settings and configuration."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "AI Social Media Manager"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # API Keys
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    langsmith_api_key: Optional[str] = Field(default=None, alias="LANGSMITH_API_KEY")

    # LangSmith
    langsmith_project: str = "aismm"
    langsmith_tracing: bool = True

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/aismm",
        alias="DATABASE_URL",
    )

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        alias="REDIS_URL",
    )

    # JWT Authentication
    jwt_secret_key: str = Field(default="change-me-in-production", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # Social Media API Keys
    twitter_api_key: Optional[str] = Field(default=None, alias="TWITTER_API_KEY")
    twitter_api_secret: Optional[str] = Field(default=None, alias="TWITTER_API_SECRET")
    twitter_access_token: Optional[str] = Field(default=None, alias="TWITTER_ACCESS_TOKEN")
    twitter_access_secret: Optional[str] = Field(default=None, alias="TWITTER_ACCESS_SECRET")

    linkedin_client_id: Optional[str] = Field(default=None, alias="LINKEDIN_CLIENT_ID")
    linkedin_client_secret: Optional[str] = Field(default=None, alias="LINKEDIN_CLIENT_SECRET")

    instagram_username: Optional[str] = Field(default=None, alias="INSTAGRAM_USERNAME")
    instagram_password: Optional[str] = Field(default=None, alias="INSTAGRAM_PASSWORD")

    facebook_app_id: Optional[str] = Field(default=None, alias="FACEBOOK_APP_ID")
    facebook_app_secret: Optional[str] = Field(default=None, alias="FACEBOOK_APP_SECRET")

    # LLM Configuration
    default_llm_model: str = "gpt-4o"
    default_temperature: float = 0.7
    max_tokens: int = 4096

    # Rate Limiting
    rate_limit_requests_per_minute: int = 60

    # File Storage
    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 50


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

