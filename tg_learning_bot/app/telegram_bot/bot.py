"""Bot 与 Dispatcher 初始化。"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update

from tg_learning_bot.app.config import get_settings
from tg_learning_bot.app.core.services import ContentService, ProgressService, RedemptionService, SubscriptionsService, UsersService
from tg_learning_bot.app.db.session import get_session_factory
from tg_learning_bot.app.logging_config import setup_logging
from tg_learning_bot.app.telegram_bot.middlewares.project_context import ProjectContextMiddleware
from tg_learning_bot.app.telegram_bot.router import setup_routers

logger = logging.getLogger(__name__)


@dataclass
class ServiceContainer:
    users: UsersService
    subscriptions: SubscriptionsService
    content: ContentService
    progress: ProgressService
    redemption: RedemptionService


async def create_bot_and_dispatcher() -> tuple[Bot, Dispatcher, ServiceContainer]:
    """初始化 Bot、Dispatcher 以及服务容器。"""

    setup_logging()
    settings = get_settings()
    bot = Bot(token=settings.telegram_bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    session_factory = get_session_factory()
    users_service = UsersService(session_factory)
    subscriptions_service = SubscriptionsService(session_factory)
    content_service = ContentService(session_factory)
    progress_service = ProgressService(session_factory)
    redemption_service = RedemptionService(session_factory, subscriptions_service)

    services = ServiceContainer(
        users=users_service,
        subscriptions=subscriptions_service,
        content=content_service,
        progress=progress_service,
        redemption=redemption_service,
    )

    # 将服务容器和默认项目记录到 bot 对象属性，便于 handler 访问
    bot.services = services  # type: ignore[attr-defined]
    bot.project_id = settings.default_project_id  # type: ignore[attr-defined]

    setup_routers(dp)
    dp.message.middleware(ProjectContextMiddleware(settings.default_project_id))
    dp.callback_query.middleware(ProjectContextMiddleware(settings.default_project_id))

    return bot, dp, services


async def process_update(bot: Bot, dp: Dispatcher, update: Update) -> None:
    """供 FastAPI Webhook 调用。"""

    await dp.feed_update(bot, update)


async def run_polling() -> None:
    """本地开发使用的 polling 启动入口。"""

    bot, dp, _ = await create_bot_and_dispatcher()
    logger.info("Starting polling mode")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run_polling())
