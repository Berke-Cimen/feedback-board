"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_ENV: Literal["development", "test", "production"] = "development"
    APP_NAME: str = "Feedback Board"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./feedback_board.db"

    # JWT
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:8000",
            "http://localhost:3000",
            "http://127.0.0.1:8000",
        ]
    )
    CORS_ALLOW_METHODS: list[str] = Field(
        default_factory=lambda: ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )
    CORS_ALLOW_HEADERS: list[str] = Field(
        default_factory=lambda: ["Authorization", "Content-Type"]
    )

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @model_validator(mode="after")
    def validate_environment_rules(self) -> "Settings":
        """Validate production-critical settings at startup."""
        if self.APP_ENV == "production":
            if self.DEBUG:
                raise ValueError("DEBUG must be disabled in production.")
            if self.SECRET_KEY == "dev-secret-key-change-in-production":
                raise ValueError("SECRET_KEY must be overridden in production.")
            if self.DATABASE_URL.startswith("sqlite"):
                raise ValueError("Production must use PostgreSQL or another server database.")
            if not self.CORS_ORIGINS:
                raise ValueError("CORS_ORIGINS must be explicitly configured in production.")

        return self


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
