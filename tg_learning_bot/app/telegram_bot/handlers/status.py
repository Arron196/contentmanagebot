"""/status 处理。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from tg_learning_bot.app.core.services import SubscriptionsService, UsersService

router = Router()


def _get_services(message: Message) -> tuple[UsersService, SubscriptionsService, int]:
    services = message.bot["services"]
    project_id: int = message.bot["project_id"]
    return services.users, services.subscriptions, project_id  # type: ignore[return-value]


@router.message(Command("status"))
async def handle_status(message: Message) -> None:
    await show_status(message)


async def show_status(message: Message | None, callback: CallbackQuery | None = None) -> None:
    if message is None:
        return
    users_service, subscriptions_service, project_id = _get_services(message)
    user = await users_service.get_by_tg_id(message.from_user.id)
    if not user:
        await message.answer("请先发送 /start 开始使用")
        return

    info = await subscriptions_service.get_subscription_info(project_id, user.id)
    if not info:
        text = "当前没有有效订阅，您可以使用兑换码开通。"
    else:
        text = f"当前订阅：<b>{info.plan_name}</b>\n到期时间：{info.expire_at}"
    if callback:
        await callback.answer()
        await callback.message.edit_text(text)  # type: ignore[union-attr]
    else:
        await message.answer(text)
