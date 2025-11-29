"""用户进度数据访问。"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Select, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Contents, ProgressStatus, UserProgress


class ProgressRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert_progress(self, project_id: int, user_id: int, content_id: int, status: ProgressStatus) -> UserProgress:
        result = await self.session.execute(
            select(UserProgress).where(
                UserProgress.project_id == project_id,
                UserProgress.user_id == user_id,
                UserProgress.content_id == content_id,
            )
        )
        existing = result.scalar_one_or_none()
        now = datetime.now(timezone.utc)
        if existing:
            await self.session.execute(
                update(UserProgress)
                .where(UserProgress.id == existing.id)
                .values(status=status, last_opened_at=now)
            )
            await self.session.commit()
            await self.session.refresh(existing)
            return existing

        progress = UserProgress(
            project_id=project_id,
            user_id=user_id,
            content_id=content_id,
            status=status,
            last_opened_at=now,
        )
        self.session.add(progress)
        await self.session.commit()
        await self.session.refresh(progress)
        return progress

    async def get_recent(self, user_id: int) -> UserProgress | None:
        stmt: Select[tuple[UserProgress]] = (
            select(UserProgress)
            .where(UserProgress.user_id == user_id)
            .order_by(UserProgress.last_opened_at.desc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_last_in_series(self, user_id: int, series_id: int) -> UserProgress | None:
        stmt = (
            select(UserProgress)
            .join(Contents, UserProgress.content_id == Contents.id)
            .where(UserProgress.user_id == user_id, Contents.series_id == series_id)
            .order_by(UserProgress.last_opened_at.desc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
