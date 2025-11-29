"""系列数据访问层。"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Series


class SeriesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_by_project(self, project_id: int, offset: int = 0, limit: int = 20) -> list[Series]:
        result = await self.session.execute(
            select(Series).where(Series.project_id == project_id, Series.is_active.is_(True)).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def get(self, series_id: int) -> Series | None:
        result = await self.session.execute(select(Series).where(Series.id == series_id))
        return result.scalar_one_or_none()
