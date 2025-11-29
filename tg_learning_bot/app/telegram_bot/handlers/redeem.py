"""兑换码相关命令。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from tg_learning_bot.app.core.services import RedemptionService, UsersService

router = Router()


def _get_services(message: Message) -> tuple[UsersService, RedemptionService, int]:
    services = message.bot["services"]
    project_id: int = message.bot["project_id"]
    return services.users, services.redemption, project_id  # type: ignore[return-value]


@router.message(Command("redeem"))
async def handle_redeem(message: Message, command: CommandObject) -> None:
    users_service, redemption_service, project_id = _get_services(message)
    user = await users_service.get_by_tg_id(message.from_user.id)
    if not user:
        user = await users_service.upsert_user(
            tg_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name or "",
            last_name=message.from_user.last_name,
        )

    if not command.args:
        await message.answer("请使用 /redeem <兑换码> 的格式提交兑换码")
        return

    code = command.args.strip()
    result = await redemption_service.redeem(project_id, user.id, code)
    if result.success:
        await message.answer(f"兑换成功！订阅到期时间：{result.expire_at}")
    else:
        await message.answer(f"兑换失败：{result.message}")
