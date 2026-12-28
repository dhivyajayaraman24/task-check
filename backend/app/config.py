from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Pulse Fit API"
    app_env: str = Field(default="development", alias="APP_ENV")
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    provider_timeout_seconds: float = Field(default=10.0, alias="PROVIDER_TIMEOUT_SECONDS")
    require_tls: bool = Field(default=False, alias="REQUIRE_TLS")
    restore_mode: bool = Field(default=False, alias="RESTORE_MODE")
    local_sqlite_path: Path = Field(default=Path("local-data/pulse_fit.sqlite3"))

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def sqlalchemy_database_url(self) -> str:
        if self.database_url:
            return self.database_url

        sqlite_path = self.local_sqlite_path
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{sqlite_path}"

    @property
    def database_backend(self) -> str:
        if self.database_url:
            return "postgresql" if self.database_url.startswith("postgres") else "external"

        return "sqlite-fallback"


@lru_cache
def get_settings() -> Settings:
    return Settings()
