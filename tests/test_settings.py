import secrets

import pytest
from pytest import MonkeyPatch
from pydantic import ValidationError

from spendlog.settings import Settings, get_settings


def test_settings_empty_secret_key_raises(monkeypatch: MonkeyPatch, base_env):
    monkeypatch.setenv("SECRET_KEY", "")
    with pytest.raises(ValidationError, match="Secret key must be set and valid"):
        Settings(_env_file=None) # type: ignore

def test_settings_missing_secret_key_raises(monkeypatch: MonkeyPatch, base_env):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None) # type: ignore

def test_settings_placeholder_secret_key_raises(monkeypatch: MonkeyPatch, base_env):
    monkeypatch.setenv("SECRET_KEY", "change-me")
    with pytest.raises(ValidationError, match="Secret key must be set and valid"):
        Settings(_env_file=None) # type: ignore

def test_settings_valid_secret_key_loads(monkeypatch: MonkeyPatch, base_env):
    secret_key = secrets.token_hex(32)
    monkeypatch.setenv("SECRET_KEY", secret_key)
    settings = Settings(_env_file=None) # type: ignore
    assert settings.secret_key == secret_key