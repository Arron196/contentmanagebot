"""进度业务逻辑。"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.repositories import ContentRepository, ProgressRepository
from tg_learning_bot.app.db.models import Contents, ProgressStatus, UserProgress


class ProgressService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def mark_read(self, project_id: int, user_id: int, content_id: int) -> UserProgress:
        async with self.session_factory() as session:
            repo = ProgressRepository(session)
            return await repo.upsert_progress(project_id, user_id, content_id, ProgressStatus.READ)

    async def get_recent(self, user_id: int) -> UserProgress | None:
        async with self.session_factory() as session:
            repo = ProgressRepository(session)
            return await repo.get_recent(user_id)

    async def get_next_content(self, user_id: int, content: Contents) -> Contents | None:
        async with self.session_factory() as session:
            content_repo = ContentRepository(session)
            return await content_repo.get_next_in_series(content.series_id, content.index)
