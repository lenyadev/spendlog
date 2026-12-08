from datetime import timedelta
from enum import StrEnum
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _get_package_version() -> str:
    try:
        return version("spendlog")
    except PackageNotFoundError:
        return "0.0.0-dev"


class LogLevel(StrEnum):
    INFO = "INFO"
    DEBUG = "DEBUG"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Settings(BaseSettings):
    database_url: str
    test_database_url: str | None = None
    secret_key: str

    app_name: str = "Spendlog API"
    app_env: str = "development"
    app_version: str = Field(default_factory=_get_package_version)
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14
    cookie_secure: bool = True
    cookie_samesite: Literal["lax", "strict", "none"] = "strict"
    log_level: LogLevel = LogLevel.INFO
    cors_origins: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def refresh_token_ttl(self) -> timedelta:
        return timedelta(days=self.refresh_token_expire_days)

    @property
    def cookie_max_age(self) -> int:
        return int(self.refresh_token_ttl.total_seconds())

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @field_validator("secret_key", mode="after")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if not value or value == "change-me":
            raise ValueError("Secret key must be set and valid")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore
