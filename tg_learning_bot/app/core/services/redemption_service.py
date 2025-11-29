"""兑换码业务逻辑。"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.repositories import (
    RedemptionCodesRepository,
    RedemptionUsagesRepository,
    SubscriptionPlansRepository,
)
from tg_learning_bot.app.core.schemas import RedeemResult
from tg_learning_bot.app.core.services.subscriptions_service import SubscriptionsService


class RedemptionService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession], subscriptions_service: SubscriptionsService) -> None:
        self.session_factory = session_factory
        self.subscriptions_service = subscriptions_service

    async def redeem(self, project_id: int, user_id: int, code: str) -> RedeemResult:
        async with self.session_factory() as session:
            codes_repo = RedemptionCodesRepository(session)
            usage_repo = RedemptionUsagesRepository(session)
            plan_repo = SubscriptionPlansRepository(session)

            code_obj = await codes_repo.get_by_code(code)
            if not code_obj:
                return RedeemResult(success=False, message="兑换码不存在")

            now = datetime.now(timezone.utc)
            if not await codes_repo.is_available(code_obj, now):
                return RedeemResult(success=False, message="兑换码已过期或已使用完")

            if await usage_repo.exists_for_user(code_obj.id, user_id):
                return RedeemResult(success=False, message="您已使用过该兑换码")

            plan = await plan_repo.get(code_obj.plan_id)
            if not plan:
                return RedeemResult(success=False, message="兑换码关联的订阅计划不存在")

            duration_days = code_obj.duration_days or plan.duration_days
            subscription_info = await self.subscriptions_service.apply_subscription(project_id, user_id, plan.id, duration_days)

            await codes_repo.increment_usage(code_obj)
            await usage_repo.create_usage(code_obj.id, user_id)

            return RedeemResult(
                success=True,
                message="兑换成功，已为您开通订阅",
                expire_at=subscription_info.expire_at,
            )
