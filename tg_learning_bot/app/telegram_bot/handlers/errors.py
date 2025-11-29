"""全局错误处理。"""
from __future__ import annotations

import logging

from aiogram import Router
from aiogram.types import ErrorEvent, Message

router = Router()
logger = logging.getLogger(__name__)


@router.errors()
async def handle_errors(event: ErrorEvent) -> None:
    logger.exception("Unhandled error: %s", event.exception)
    update = event.update
    if isinstance(update, Message):
        await update.answer("发生了一点问题，请稍后再试")
