"""订阅业务逻辑。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.repositories import SubscriptionPlansRepository, SubscriptionsRepository
from tg_learning_bot.app.core.schemas import SubscriptionInfo
from tg_learning_bot.app.db.models import SubscriptionStatus


class SubscriptionsService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def get_subscription_info(self, project_id: int, user_id: int) -> SubscriptionInfo | None:
        async with self.session_factory() as session:
            repo = SubscriptionsRepository(session)
            subscriber = await repo.get_active_for_user(project_id, user_id)
            if not subscriber:
                return None
            plan_repo = SubscriptionPlansRepository(session)
            plan = await plan_repo.get(subscriber.plan_id)
            if not plan:
                return None
            return SubscriptionInfo(
                project_id=project_id,
                plan_name=plan.name,
                expire_at=subscriber.expire_at,
                status=subscriber.status,
            )

    async def apply_subscription(self, project_id: int, user_id: int, plan_id: int, duration_days: int | None = None) -> SubscriptionInfo:
        async with self.session_factory() as session:
            repo = SubscriptionsRepository(session)
            plan_repo = SubscriptionPlansRepository(session)
            plan = await plan_repo.get(plan_id)
            if plan is None:
                raise ValueError("订阅计划不存在")

            now = datetime.now(timezone.utc)
            expire_at = now + timedelta(days=duration_days or plan.duration_days)
            subscriber = await repo.upsert_subscription(project_id, user_id, plan_id, expire_at)
            return SubscriptionInfo(
                project_id=project_id,
                plan_name=plan.name,
                expire_at=subscriber.expire_at,
                status=subscriber.status,
            )

    async def is_active(self, project_id: int, user_id: int) -> bool:
        info = await self.get_subscription_info(project_id, user_id)
        if not info:
            return False
        expire_at = info.expire_at
        if expire_at.tzinfo is None:
            expire_at = expire_at.replace(tzinfo=timezone.utc)
        return expire_at > datetime.now(timezone.utc) and info.status == SubscriptionStatus.ACTIVE
