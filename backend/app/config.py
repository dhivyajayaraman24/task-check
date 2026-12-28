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
    identity_provider_enabled: bool = Field(default=False, alias="IDENTITY_PROVIDER_ENABLED")
    identity_authority_url: str | None = Field(default=None, alias="IDENTITY_AUTHORITY_URL")
    identity_client_id: str | None = Field(default=None, alias="IDENTITY_CLIENT_ID")
    identity_client_secret: str | None = Field(default=None, alias="IDENTITY_CLIENT_SECRET")
    identity_redirect_uri: str | None = Field(default=None, alias="IDENTITY_REDIRECT_URI")
    session_cookie_name: str = Field(default="pulse_fit_session", alias="SESSION_COOKIE_NAME")
    session_signing_key: str | None = Field(default=None, alias="SESSION_SIGNING_KEY")
    trusted_identity_header: str = Field(
        default="x-pulse-identity-subject",
        alias="TRUSTED_IDENTITY_HEADER",
    )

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
