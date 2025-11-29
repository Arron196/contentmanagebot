"""Pydantic 数据传输模型。"""
from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel

from tg_learning_bot.app.db.models import SubscriptionStatus


class SubscriptionInfo(BaseModel):
    project_id: int
    plan_name: str
    expire_at: datetime
    status: SubscriptionStatus


class RedeemResult(BaseModel):
    success: bool
    message: str
    expire_at: datetime | None = None
