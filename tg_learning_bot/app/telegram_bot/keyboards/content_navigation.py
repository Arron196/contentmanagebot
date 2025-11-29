"""内容浏览相关键盘。"""
from __future__ import annotations

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class SeriesPageCallback(CallbackData, prefix="series"):
    page: int


class ContentPageCallback(CallbackData, prefix="content"):
    series_id: int
    page: int


class ContentOpenCallback(CallbackData, prefix="open"):
    content_id: int


def build_series_keyboard(page: int, has_prev: bool, has_next: bool, series_titles: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(text=title, callback_data=ContentPageCallback(series_id=series_id, page=0).pack())]
        for series_id, title in series_titles
    ]
    nav_buttons: list[InlineKeyboardButton] = []
    if has_prev:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ 上一页", callback_data=SeriesPageCallback(page=page - 1).pack()))
    if has_next:
        nav_buttons.append(InlineKeyboardButton(text="下一页 ➡️", callback_data=SeriesPageCallback(page=page + 1).pack()))
    if nav_buttons:
        buttons.append(nav_buttons)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def build_content_keyboard(series_id: int, page: int, has_prev: bool, has_next: bool, contents: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    buttons: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(text=title, callback_data=ContentOpenCallback(content_id=content_id).pack())]
        for content_id, title in contents
    ]
    nav_buttons: list[InlineKeyboardButton] = []
    if has_prev:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ 上一页", callback_data=ContentPageCallback(series_id=series_id, page=page - 1).pack())
        )
    if has_next:
        nav_buttons.append(
            InlineKeyboardButton(text="下一页 ➡️", callback_data=ContentPageCallback(series_id=series_id, page=page + 1).pack())
        )
    if nav_buttons:
        buttons.append(nav_buttons)
    return InlineKeyboardMarkup(inline_keyboard=buttons)
