from __future__ import annotations

import pytest

from tg_learning_bot.app.telegram_bot.bot import ServiceContainer, create_bot_and_dispatcher


@pytest.mark.asyncio
async def test_create_bot_and_dispatcher() -> None:
    bot, dp, services = await create_bot_and_dispatcher()
    assert isinstance(services, ServiceContainer)
    assert services.users is not None
    assert services.subscriptions is not None

    # 关闭 bot session，避免测试结束时挂起任务
    await bot.session.close()
    await dp.storage.close()
