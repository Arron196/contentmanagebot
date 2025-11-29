"""内容数据访问层。"""
from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Contents


class ContentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_by_series(self, series_id: int, offset: int = 0, limit: int = 10) -> list[Contents]:
        stmt: Select[tuple[Contents]] = (
            select(Contents)
            .where(Contents.series_id == series_id)
            .order_by(Contents.index.asc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_series(self, series_id: int) -> int:
        result = await self.session.execute(select(Contents).where(Contents.series_id == series_id))
        return len(result.scalars().all())

    async def get(self, content_id: int) -> Contents | None:
        result = await self.session.execute(select(Contents).where(Contents.id == content_id))
        return result.scalar_one_or_none()

    async def get_next_in_series(self, series_id: int, current_index: int) -> Contents | None:
        stmt = (
            select(Contents)
            .where(Contents.series_id == series_id, Contents.index > current_index)
            .order_by(Contents.index.asc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
