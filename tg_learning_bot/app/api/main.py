"""FastAPI 集成入口。"""
from __future__ import annotations

import asyncio
import logging

from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Request

from tg_learning_bot.app.db.session import init_engine
from tg_learning_bot.app.telegram_bot.bot import create_bot_and_dispatcher, process_update

logger = logging.getLogger(__name__)

app = FastAPI(title="tg_learning_bot API")
bot_instance = None
dispatcher_instance = None


@app.on_event("startup")
async def on_startup() -> None:
    global bot_instance, dispatcher_instance
    await init_engine()
    bot_instance, dispatcher_instance, _ = await create_bot_and_dispatcher()
    logger.info("FastAPI 应用启动完成")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request) -> dict[str, str]:
    if bot_instance is None or dispatcher_instance is None:
        raise HTTPException(status_code=503, detail="Bot not ready")
    data = await request.json()
    update = Update.model_validate(data)
    asyncio.create_task(process_update(bot_instance, dispatcher_instance, update))
    return {"status": "accepted"}
