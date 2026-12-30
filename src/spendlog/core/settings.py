import tomllib
from datetime import timedelta
from enum import StrEnum
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Literal, Self
from zoneinfo import ZoneInfo

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


def _get_package_version() -> str:
    try:
        return version("spendlog")
    except PackageNotFoundError:
        path = Path(__file__).resolve().parents[2] / "pyproject.toml"
        if not path.is_file():
            return "0.0.0-dev"
        return tomllib.loads(path.read_text(encoding="utf-8"))["project"]["version"]


class LogLevel(StrEnum):
    INFO = "INFO"
    DEBUG = "DEBUG"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Settings(BaseSettings):
    postgres_user: str = "spendlog"
    postgres_password: str = ""
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "spendlog"
    test_postgres_db: str = "spendlog_test"

    database_url: str | None = None
    test_database_url: str | None = None

    secret_key: str
    bot_api_secret: str = ""

    app_name: str = "Spendlog API"
    app_env: Literal["dev", "prod"] = "dev"
    app_version: str = Field(default_factory=_get_package_version)

    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14

    cookie_secure: bool = False
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    cors_origins: str = ""

    allow_registration: bool = True
    log_level: LogLevel = LogLevel.INFO
    default_timezone: ZoneInfo = ZoneInfo("Europe/Moscow")
    worker_interval_seconds: int = 300

    exporter_bin_path: str = "exporter/target/release/spendlog-exporter"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def build_db_urls(self) -> Self:
        if not self.database_url:
            self.database_url = URL.create(
                drivername="postgresql+asyncpg",
                username=self.postgres_user,
                password=self.postgres_password,
                host=self.postgres_host,
                port=self.postgres_port,
                database=self.postgres_db,
            ).render_as_string(hide_password=False)
        if not self.test_database_url:
            self.test_database_url = URL.create(
                drivername="postgresql+asyncpg",
                username=self.postgres_user,
                password=self.postgres_password,
                host=self.postgres_host,
                port=self.postgres_port,
                database=self.test_postgres_db,
            ).render_as_string(hide_password=False)

        return self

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
