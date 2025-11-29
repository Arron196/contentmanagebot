"""主菜单键盘。"""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def build_main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📚 浏览内容", callback_data="menu:content")],
            [InlineKeyboardButton(text="▶️ 继续阅读", callback_data="menu:continue")],
            [InlineKeyboardButton(text="🎟️ 使用兑换码", callback_data="menu:redeem")],
            [InlineKeyboardButton(text="ℹ️ 我的状态", callback_data="menu:status")],
        ]
    )
