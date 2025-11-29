"""项目访问层。"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Projects


class ProjectsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_default(self) -> Projects | None:
        result = await self.session.execute(select(Projects).where(Projects.is_default.is_(True)))
        return result.scalar_one_or_none()

    async def get_by_id(self, project_id: int) -> Projects | None:
        result = await self.session.execute(select(Projects).where(Projects.id == project_id))
        return result.scalar_one_or_none()
