"""兑换码相关查询。"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import RedemptionCodes


class RedemptionCodesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_code(self, code: str) -> RedemptionCodes | None:
        result = await self.session.execute(select(RedemptionCodes).where(RedemptionCodes.code == code))
        return result.scalar_one_or_none()

    async def increment_usage(self, code_obj: RedemptionCodes) -> RedemptionCodes:
        code_obj.used_count += 1
        await self.session.execute(
            update(RedemptionCodes).where(RedemptionCodes.id == code_obj.id).values(used_count=code_obj.used_count)
        )
        await self.session.commit()
        await self.session.refresh(code_obj)
        return code_obj

    async def is_available(self, code_obj: RedemptionCodes, now: datetime) -> bool:
        if code_obj.expires_at and code_obj.expires_at < now:
            return False
        return code_obj.used_count < code_obj.max_uses
