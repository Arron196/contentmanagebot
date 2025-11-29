"""订阅相关数据访问。"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Subscribers, SubscriptionPlans, SubscriptionStatus


class SubscriptionsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_active_for_user(self, project_id: int, user_id: int) -> Subscribers | None:
        result = await self.session.execute(
            select(Subscribers).where(
                Subscribers.project_id == project_id,
                Subscribers.user_id == user_id,
                Subscribers.status == SubscriptionStatus.ACTIVE,
            )
        )
        return result.scalar_one_or_none()

    async def upsert_subscription(self, project_id: int, user_id: int, plan_id: int, expire_at: datetime) -> Subscribers:
        existing = await self.get_active_for_user(project_id, user_id)
        if existing:
            await self.session.execute(
                update(Subscribers)
                .where(Subscribers.id == existing.id)
                .values(plan_id=plan_id, expire_at=expire_at, status=SubscriptionStatus.ACTIVE)
            )
            await self.session.commit()
            await self.session.refresh(existing)
            return existing

        subscriber = Subscribers(
            project_id=project_id,
            user_id=user_id,
            plan_id=plan_id,
            expire_at=expire_at,
            status=SubscriptionStatus.ACTIVE,
        )
        self.session.add(subscriber)
        await self.session.commit()
        await self.session.refresh(subscriber)
        return subscriber


class SubscriptionPlansRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, plan_id: int) -> SubscriptionPlans | None:
        result = await self.session.execute(select(SubscriptionPlans).where(SubscriptionPlans.id == plan_id))
        return result.scalar_one_or_none()
