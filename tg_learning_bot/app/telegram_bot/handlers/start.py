"""/start 处理。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from tg_learning_bot.app.core.services.users_service import UsersService
from tg_learning_bot.app.telegram_bot.keyboards.main_menu import build_main_menu

router = Router()


@router.message(CommandStart())
async def handle_start(message: Message) -> None:
    """欢迎并记录用户。"""

    services: UsersService = message.bot["services"].users  # type: ignore[index]
    await services.upsert_user(
        tg_user_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name or "",
        last_name=message.from_user.last_name,
    )
    welcome_text = (
        "欢迎来到学习订阅机器人！\n"
        "你可以通过下方菜单浏览内容、继续学习或查看订阅状态。"
    )
    await message.answer(welcome_text, reply_markup=build_main_menu())


@router.callback_query(lambda c: c.data == "menu:status")
async def _menu_status(callback: CallbackQuery) -> None:
    from tg_learning_bot.app.telegram_bot.handlers.status import show_status

    await show_status(callback.message, callback)  # type: ignore[arg-type]


@router.callback_query(lambda c: c.data == "menu:content")
async def _menu_content(callback: CallbackQuery) -> None:
    from tg_learning_bot.app.telegram_bot.handlers.content import start_browsing

    await start_browsing(callback.message, callback)  # type: ignore[arg-type]


@router.callback_query(lambda c: c.data == "menu:continue")
async def _menu_continue(callback: CallbackQuery) -> None:
    from tg_learning_bot.app.telegram_bot.handlers.continue_reading import handle_continue

    await handle_continue(callback.message, callback)  # type: ignore[arg-type]


@router.callback_query(lambda c: c.data == "menu:redeem")
async def _menu_redeem(callback: CallbackQuery) -> None:
    await callback.answer("请直接发送 /redeem 激活码 使用兑换码", show_alert=False)
