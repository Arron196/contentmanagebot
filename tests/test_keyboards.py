from __future__ import annotations

from tg_learning_bot.app.telegram_bot.keyboards.content_navigation import (
    ContentOpenCallback,
    build_content_keyboard,
    build_series_keyboard,
)
from tg_learning_bot.app.telegram_bot.keyboards.main_menu import build_main_menu


def test_main_menu_keyboard() -> None:
    keyboard = build_main_menu()
    assert len(keyboard.inline_keyboard) == 4
    assert keyboard.inline_keyboard[0][0].callback_data == "menu:content"


def test_series_keyboard_navigation() -> None:
    keyboard = build_series_keyboard(page=1, has_prev=True, has_next=True, series_titles=[(1, "A"), (2, "B")])
    # 2 series rows + 1 nav row
    assert len(keyboard.inline_keyboard) == 3
    nav_row = keyboard.inline_keyboard[-1]
    assert any(button.text.startswith("⬅️") for button in nav_row)
    assert any(button.text.endswith("➡️") for button in nav_row)


def test_content_keyboard_navigation() -> None:
    keyboard = build_content_keyboard(series_id=5, page=0, has_prev=False, has_next=True, contents=[(11, "C1")])
    assert keyboard.inline_keyboard[0][0].callback_data == ContentOpenCallback(content_id=11).pack()
    assert len(keyboard.inline_keyboard) == 2
    nav_row = keyboard.inline_keyboard[-1]
    assert nav_row[0].callback_data is not None
