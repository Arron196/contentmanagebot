"""数据库会话与引擎配置。"""
from __future__ import annotations

import logging
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from tg_learning_bot.app.config import get_settings

logger = logging.getLogger(__name__)

_settings = get_settings()
engine: AsyncEngine = create_async_engine(_settings.database_url, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """提供 sessionmaker，便于注入。"""

    return SessionLocal


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI 依赖示例，提供会话。"""

    async with SessionLocal() as session:
        yield session


async def init_engine() -> None:
    """应用启动时调用，测试数据库连接。"""

    async with engine.begin():
        logger.info("Database engine initialized")
