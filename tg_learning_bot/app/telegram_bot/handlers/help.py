"""/help 处理。"""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()


@router.message(Command("help"))
async def handle_help(message: Message) -> None:
    help_text = (
        "可用命令：\n"
        "/start - 开始并展示菜单\n"
        "/help - 查看帮助\n"
        "/status - 查看订阅状态\n"
        "/redeem <CODE> - 使用兑换码\n"
        "/content - 浏览内容库\n"
        "/continue - 继续上次阅读"
    )
    await message.answer(help_text)
