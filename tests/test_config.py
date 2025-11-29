from __future__ import annotations

import os

import pytest

from tg_learning_bot.app.config import Settings, get_settings


def test_settings_loading(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "DUMMY_TOKEN")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///./override.db")
    monkeypatch.setenv("DEFAULT_PROJECT_ID", "2")
    get_settings.cache_clear()

    settings = get_settings()

    assert isinstance(settings, Settings)
    assert settings.telegram_bot_token == "DUMMY_TOKEN"
    assert settings.database_url.endswith("override.db")
    assert settings.default_project_id == 2

    # 复原缓存，避免影响其他测试
    get_settings.cache_clear()
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ.pop("DATABASE_URL", None)
    os.environ.pop("DEFAULT_PROJECT_ID", None)
