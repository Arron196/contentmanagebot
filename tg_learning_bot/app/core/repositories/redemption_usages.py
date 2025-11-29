"""兑换码使用记录访问。"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import RedemptionUsages


class RedemptionUsagesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def exists_for_user(self, code_id: int, user_id: int) -> bool:
        result = await self.session.execute(
            select(RedemptionUsages).where(RedemptionUsages.code_id == code_id, RedemptionUsages.user_id == user_id)
        )
        return result.scalar_one_or_none() is not None

    async def create_usage(self, code_id: int, user_id: int) -> RedemptionUsages:
        usage = RedemptionUsages(code_id=code_id, user_id=user_id)
        self.session.add(usage)
        await self.session.commit()
        await self.session.refresh(usage)
        return usage
