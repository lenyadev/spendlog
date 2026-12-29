from functools import cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_ENV, extra="ignore")

    bot_token: SecretStr = Field(min_length=1)
    bot_api_secret: str
    api_url: str = "http://localhost:8000"
    proxy_url: str | None = None


@cache
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
