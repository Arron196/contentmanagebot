"""内容与系列业务逻辑。"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.repositories import ContentRepository, SeriesRepository
from tg_learning_bot.app.db.models import Contents, Series


class ContentService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def list_series(self, project_id: int, offset: int = 0, limit: int = 20) -> list[Series]:
        async with self.session_factory() as session:
            repo = SeriesRepository(session)
            return await repo.list_by_project(project_id, offset=offset, limit=limit)

    async def list_contents(self, series_id: int, offset: int = 0, limit: int = 5) -> list[Contents]:
        async with self.session_factory() as session:
            repo = ContentRepository(session)
            return await repo.list_by_series(series_id, offset=offset, limit=limit)

    async def count_contents(self, series_id: int) -> int:
        async with self.session_factory() as session:
            repo = ContentRepository(session)
            return await repo.count_by_series(series_id)

    async def get_content(self, content_id: int) -> Contents | None:
        async with self.session_factory() as session:
            repo = ContentRepository(session)
            return await repo.get(content_id)

    async def get_next_in_series(self, series_id: int, current_index: int) -> Contents | None:
        async with self.session_factory() as session:
            repo = ContentRepository(session)
            return await repo.get_next_in_series(series_id, current_index)
