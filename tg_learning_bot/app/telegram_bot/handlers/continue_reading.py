"""/continue 处理继续阅读。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from tg_learning_bot.app.core.services import ContentService, ProgressService, UsersService

router = Router()


def _get_services(message: Message) -> tuple[UsersService, ContentService, ProgressService, int]:
    services = message.bot["services"]
    project_id: int = message.bot["project_id"]
    return services.users, services.content, services.progress, project_id  # type: ignore[return-value]


@router.message(Command("continue"))
async def handle_continue(message: Message) -> None:
    await _continue_logic(message)


async def handle_continue_callback(callback: CallbackQuery) -> None:
    await _continue_logic(callback.message, callback)


async def _continue_logic(message: Message | None, callback: CallbackQuery | None = None) -> None:
    if message is None:
        return
    users_service, content_service, progress_service, project_id = _get_services(message)
    user = await users_service.get_by_tg_id(message.from_user.id)
    if not user:
        await (callback.answer("请先 /start", show_alert=True) if callback else message.answer("请先 /start"))
        return

    recent = await progress_service.get_recent(user.id)
    if not recent:
        await (callback.answer("暂无阅读记录，请从 /content 开始", show_alert=True) if callback else message.answer("暂无阅读记录，请从 /content 开始"))
        return

    current_content = await content_service.get_content(recent.content_id)
    if not current_content:
        await (callback.answer("找不到最近的内容", show_alert=True) if callback else message.answer("找不到最近的内容"))
        return

    next_content = await content_service.get_next_in_series(current_content.series_id, current_content.index)
    target = next_content or current_content

    await progress_service.mark_read(project_id, user.id, target.id)
    await (callback.answer() if callback else None)
    text = f"<b>{target.title}</b>\n\n{target.body_text or '该内容暂无正文'}"
    await message.answer(text)
