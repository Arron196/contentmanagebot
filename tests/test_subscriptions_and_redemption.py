from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.services.redemption_service import RedemptionService
from tg_learning_bot.app.core.services.subscriptions_service import SubscriptionsService
from tg_learning_bot.app.db.models import (
    Projects,
    RedemptionCodes,
    SubscriptionPlans,
    Subscribers,
    Users,
)


async def _seed_base(session: AsyncSession) -> tuple[Projects, Users, SubscriptionPlans, RedemptionCodes]:
    project = Projects(name="Demo", is_default=True)
    user = Users(tg_user_id=999, username="redeemer", first_name="Redeem", last_name=None)
    plan = SubscriptionPlans(project_id=1, name="月度", duration_days=30, description=None, is_active=True)

    session.add_all([project])
    await session.commit()
    await session.refresh(project)

    plan.project_id = project.id
    session.add_all([user, plan])
    await session.commit()
    await session.refresh(user)
    await session.refresh(plan)

    code = RedemptionCodes(
        project_id=project.id,
        code="VIP-1M",
        plan_id=plan.id,
        duration_days=None,
        max_uses=1,
        used_count=0,
    )
    session.add(code)
    await session.commit()
    await session.refresh(code)
    return project, user, plan, code


@pytest.mark.asyncio
async def test_subscription_service_apply(session_factory: async_sessionmaker[AsyncSession]) -> None:
    service = SubscriptionsService(session_factory)

    async with session_factory() as session:
        project = Projects(name="Test", is_default=True)
        user = Users(tg_user_id=1001, username="sub", first_name="Sub", last_name=None)
        plan = SubscriptionPlans(project_id=1, name="年度", duration_days=365, description=None, is_active=True)
        session.add(project)
        await session.commit()
        await session.refresh(project)
        plan.project_id = project.id
        session.add_all([user, plan])
        await session.commit()
        await session.refresh(user)
        await session.refresh(plan)

    info = await service.apply_subscription(project.id, user.id, plan.id)
    assert info.plan_name == "年度"
    expire_at = info.expire_at.replace(tzinfo=info.expire_at.tzinfo or timezone.utc)
    assert expire_at > datetime.now(timezone.utc)

    stored = await service.get_subscription_info(project.id, user.id)
    assert stored is not None
    assert stored.plan_name == "年度"
    assert await service.is_active(project.id, user.id)


@pytest.mark.asyncio
async def test_redeem_code_flow(session_factory: async_sessionmaker[AsyncSession]) -> None:
    subs_service = SubscriptionsService(session_factory)
    redemption_service = RedemptionService(session_factory, subs_service)

    async with session_factory() as session:
        project, user, plan, code = await _seed_base(session)

    first_result = await redemption_service.redeem(project.id, user.id, code.code)
    assert first_result.success is True
    assert isinstance(first_result.expire_at, datetime)

    second_result = await redemption_service.redeem(project.id, user.id, code.code)
    assert second_result.success is False
    assert "已使用" in second_result.message

    async with session_factory() as session:
        sub = await session.get(Subscribers, 1)
        refreshed_code = await session.get(RedemptionCodes, code.id)
        assert sub is not None
        assert refreshed_code is not None
        assert refreshed_code.used_count == 1
