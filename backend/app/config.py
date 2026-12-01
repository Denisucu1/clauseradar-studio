"""Centralized application settings loaded from environment variables or .env."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ClauseRadar Studio API"
    app_version: str = "0.1.0"

    # Defaults to local SQLite so the app works immediately without Docker;
    # set DATABASE_URL to PostgreSQL + pgvector in production / Docker Compose.
    database_url: str = "sqlite:///./clauseradar.db"
    redis_url: str = "redis://localhost:6380/0"

    jwt_secret: str = "dev-secret-key-change-in-production-minimum-32-bytes"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # Optional 100% Free AI providers (falls back to deterministic engine when empty)
    gemini_api_key: str = ""
    groq_api_key: str = ""
    ollama_base_url: str = ""
    ollama_model: str = "llama3.2"

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql")

    @property
    def active_ai_provider(self) -> str:
        if self.gemini_api_key:
            return "gemini"
        if self.groq_api_key:
            return "groq"
        if self.ollama_base_url:
            return "ollama"
        return "deterministic-local"


settings = Settings()
