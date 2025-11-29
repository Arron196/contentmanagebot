"""内容浏览与分页。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from tg_learning_bot.app.core.services import ContentService, ProgressService, UsersService
from tg_learning_bot.app.telegram_bot.keyboards.content_navigation import (
    ContentOpenCallback,
    ContentPageCallback,
    SeriesPageCallback,
    build_content_keyboard,
    build_series_keyboard,
)

router = Router()
SERIES_PAGE_SIZE = 5
CONTENT_PAGE_SIZE = 5


def _get_services(message: Message) -> tuple[UsersService, ContentService, ProgressService, int]:
    services = message.bot["services"]
    project_id: int = message.bot["project_id"]
    return services.users, services.content, services.progress, project_id  # type: ignore[return-value]


@router.message(Command("content"))
async def handle_content(message: Message) -> None:
    await start_browsing(message)


async def start_browsing(message: Message | None, callback: CallbackQuery | None = None, page: int = 0) -> None:
    if message is None:
        return
    users_service, content_service, _, project_id = _get_services(message)
    user = await users_service.get_by_tg_id(message.from_user.id)
    if not user:
        await message.answer("请先发送 /start 开始使用")
        return

    offset = page * SERIES_PAGE_SIZE
    series_list = await content_service.list_series(project_id, offset=offset, limit=SERIES_PAGE_SIZE)
    has_next = len(series_list) == SERIES_PAGE_SIZE
    has_prev = page > 0
    keyboard = build_series_keyboard(page, has_prev, has_next, [(s.id, s.title) for s in series_list])
    text = "请选择想要学习的系列："
    if callback:
        await callback.answer()
        await callback.message.edit_text(text, reply_markup=keyboard)  # type: ignore[union-attr]
    else:
        await message.answer(text, reply_markup=keyboard)


@router.callback_query(SeriesPageCallback.filter())
async def series_page(callback: CallbackQuery, callback_data: SeriesPageCallback) -> None:
    await start_browsing(callback.message, callback, page=callback_data.page)


@router.callback_query(ContentPageCallback.filter())
async def content_page(callback: CallbackQuery, callback_data: ContentPageCallback) -> None:
    message = callback.message
    if message is None:
        return
    users_service, content_service, progress_service, _ = _get_services(message)
    user = await users_service.get_by_tg_id(callback.from_user.id)
    if not user:
        await callback.answer("请先 /start", show_alert=True)
        return

    page = callback_data.page
    offset = page * CONTENT_PAGE_SIZE
    contents = await content_service.list_contents(callback_data.series_id, offset=offset, limit=CONTENT_PAGE_SIZE)
    has_next = len(contents) == CONTENT_PAGE_SIZE
    has_prev = page > 0

    recent_progress = await progress_service.get_recent(user.id)
    read_ids = {recent_progress.content_id} if recent_progress else set()

    keyboard = build_content_keyboard(
        callback_data.series_id,
        page,
        has_prev,
        has_next,
        [
            (c.id, f"✅ {c.title}" if c.id in read_ids else c.title)
            for c in contents
        ],
    )
    await callback.answer()
    await callback.message.edit_text(f"系列内容：第 {page + 1} 页", reply_markup=keyboard)  # type: ignore[union-attr]


@router.callback_query(ContentOpenCallback.filter())
async def open_content(callback: CallbackQuery, callback_data: ContentOpenCallback) -> None:
    message = callback.message
    if message is None:
        return
    users_service, content_service, progress_service, project_id = _get_services(message)
    user = await users_service.get_by_tg_id(callback.from_user.id)
    if not user:
        await callback.answer("请先 /start", show_alert=True)
        return

    content = await content_service.get_content(callback_data.content_id)
    if not content:
        await callback.answer("找不到内容，可能已下架", show_alert=True)
        return

    await progress_service.mark_read(project_id, user.id, content.id)

    if content.body_text:
        await callback.message.answer(f"<b>{content.title}</b>\n\n{content.body_text}")
    else:
        await callback.message.answer(f"<b>{content.title}</b>")
    await callback.answer()
