"""测试通用配置与数据库辅助."""
from __future__ import annotations

import os
import sys
from collections.abc import AsyncIterator
from pathlib import Path

# 确保包可被导入
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from tg_learning_bot.app.config import get_settings
from tg_learning_bot.app.db.base import Base

# 为测试设置默认环境变量，避免依赖外部 .env
TEST_DB_FILE = Path(__file__).parent / "test_app.db"
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "123456:TESTTOKEN")
os.environ.setdefault("DATABASE_URL", f"sqlite+aiosqlite:///{TEST_DB_FILE}")
os.environ.setdefault("USE_WEBHOOK", "false")
os.environ.setdefault("DEFAULT_PROJECT_ID", "1")

# 清理缓存，确保上述环境变量被读取
get_settings.cache_clear()


@pytest_asyncio.fixture()
async def session_factory(tmp_path) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    """创建独立的 SQLite 数据库与 sessionmaker。"""

    db_file = tmp_path / "test.sqlite"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    try:
        yield factory
    finally:
        await engine.dispose()


@pytest_asyncio.fixture()
async def session(session_factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncSession]:
    """提供基础会话实例。"""

    async with session_factory() as db:
        yield db
