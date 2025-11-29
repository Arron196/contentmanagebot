"""统一注册 Bot 路由。"""
from __future__ import annotations

from aiogram import Dispatcher

from tg_learning_bot.app.telegram_bot.handlers import content, continue_reading, errors, help, redeem, start, status


def setup_routers(dp: Dispatcher) -> None:
    """注册所有 handlers。"""

    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(status.router)
    dp.include_router(redeem.router)
    dp.include_router(content.router)
    dp.include_router(continue_reading.router)
    dp.include_router(errors.router)
