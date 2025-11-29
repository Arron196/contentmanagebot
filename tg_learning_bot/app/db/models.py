"""ORM 模型定义。"""
from __future__ import annotations

import enum
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tg_learning_bot.app.db.base import Base


class ContentType(str, enum.Enum):
    TEXT = "text"
    FILE = "file"
    MIXED = "mixed"


class ProgressStatus(str, enum.Enum):
    UNREAD = "unread"
    READ = "read"


class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"


class Users(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    subscriptions: Mapped[list["Subscribers"]] = relationship(back_populates="user")
    progresses: Mapped[list["UserProgress"]] = relationship(back_populates="user")
    redemption_usages: Mapped[list["RedemptionUsages"]] = relationship(back_populates="user")


class Projects(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    series: Mapped[list["Series"]] = relationship(back_populates="project")
    contents: Mapped[list["Contents"]] = relationship(back_populates="project")
    subscription_plans: Mapped[list["SubscriptionPlans"]] = relationship(back_populates="project")
    redemption_codes: Mapped[list["RedemptionCodes"]] = relationship(back_populates="project")


class Series(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped[Projects] = relationship(back_populates="series")
    contents: Mapped[list["Contents"]] = relationship(back_populates="series")


class Contents(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    series_id: Mapped[int] = mapped_column(ForeignKey("series.id"))
    index: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(255))
    body_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    tg_file_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content_type: Mapped[ContentType] = mapped_column(Enum(ContentType), default=ContentType.TEXT)
    allow_forward: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped[Projects] = relationship(back_populates="contents")
    series: Mapped[Series] = relationship(back_populates="contents")
    progresses: Mapped[list["UserProgress"]] = relationship(back_populates="content")

    __table_args__ = (
        UniqueConstraint("project_id", "series_id", "index", name="uix_content_series_index"),
    )


class UserProgress(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    content_id: Mapped[int] = mapped_column(ForeignKey("contents.id"))
    status: Mapped[ProgressStatus] = mapped_column(Enum(ProgressStatus), default=ProgressStatus.READ)
    last_opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[Users] = relationship(back_populates="progresses")
    content: Mapped[Contents] = relationship(back_populates="progresses")

    __table_args__ = (
        UniqueConstraint("project_id", "user_id", "content_id", name="uix_progress_unique"),
    )


class SubscriptionPlans(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    name: Mapped[str] = mapped_column(String(255))
    duration_days: Mapped[int] = mapped_column(Integer)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    project: Mapped[Projects] = relationship(back_populates="subscription_plans")
    subscribers: Mapped[list["Subscribers"]] = relationship(back_populates="plan")
    redemption_codes: Mapped[list["RedemptionCodes"]] = relationship(back_populates="plan")


class Subscribers(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    plan_id: Mapped[int] = mapped_column(ForeignKey("subscriptionplans.id"))
    expire_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[SubscriptionStatus] = mapped_column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)

    user: Mapped[Users] = relationship(back_populates="subscriptions")
    plan: Mapped[SubscriptionPlans] = relationship(back_populates="subscribers")

    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uix_subscribers_project_user"),
    )


class RedemptionCodes(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    code: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("subscriptionplans.id"))
    duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_uses: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    used_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    extra_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    project: Mapped[Projects] = relationship(back_populates="redemption_codes")
    plan: Mapped[SubscriptionPlans] = relationship(back_populates="redemption_codes")
    usages: Mapped[list["RedemptionUsages"]] = relationship(back_populates="code_ref")

    __table_args__ = (
        CheckConstraint("max_uses > 0", name="ck_redemption_max_uses_positive"),
    )


class RedemptionUsages(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code_id: Mapped[int] = mapped_column(ForeignKey("redemptioncodes.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    code_ref: Mapped[RedemptionCodes] = relationship(back_populates="usages")
    user: Mapped[Users] = relationship(back_populates="redemption_usages")

    __table_args__ = (
        UniqueConstraint("code_id", "user_id", name="uix_code_user_once"),
    )
