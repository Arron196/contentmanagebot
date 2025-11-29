"""预留的项目上下文中间件。"""
from __future__ import annotations

from typing import Any, Callable, Dict, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class ProjectContextMiddleware(BaseMiddleware):
    """将默认 project_id 注入 handler data，未来可按来源动态切换。"""

    def __init__(self, project_id: int) -> None:
        super().__init__()
        self.project_id = project_id

    async def __call__(
        self, handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]], event: TelegramObject, data: Dict[str, Any]
    ) -> Any:
        data["project_id"] = self.project_id
        return await handler(event, data)
