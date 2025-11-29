"""命令行启动 polling 模式。"""
from __future__ import annotations

import asyncio

from tg_learning_bot.app.telegram_bot.bot import run_polling

if __name__ == "__main__":
    asyncio.run(run_polling())
