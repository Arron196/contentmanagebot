"""允许 python -m tg_learning_bot 运行 polling。"""
from __future__ import annotations

import asyncio

from tg_learning_bot.app.telegram_bot.bot import run_polling


def main() -> None:
    asyncio.run(run_polling())


if __name__ == "__main__":
    main()
