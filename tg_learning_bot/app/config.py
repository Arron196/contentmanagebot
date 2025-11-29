"""应用配置加载模块，使用 Pydantic BaseSettings."""
from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置."""

    telegram_bot_token: str = Field(...)
    database_url: str = Field(...)
    webhook_url: str | None = Field(None)
    use_webhook: bool = Field(False)
    default_project_id: int = Field(1)

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


@lru_cache
def get_settings() -> Settings:
    """获取全局配置实例，带缓存。"""

    return Settings()
