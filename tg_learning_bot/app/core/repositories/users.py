"""用户数据访问层。"""
from __future__ import annotations

from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.db.models import Users


class UsersRepository:
    """封装用户表的常用查询。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_tg_user_id(self, tg_user_id: int) -> Users | None:
        result = await self.session.execute(select(Users).where(Users.tg_user_id == tg_user_id))
        return result.scalar_one_or_none()

    async def create_or_update(self, tg_user_id: int, username: str | None, first_name: str, last_name: str | None) -> Users:
        existing = await self.get_by_tg_user_id(tg_user_id)
        if existing:
            await self.session.execute(
                update(Users)
                .where(Users.id == existing.id)
                .values(username=username, first_name=first_name, last_name=last_name)
            )
            await self.session.commit()
            await self.session.refresh(existing)
            return existing

        new_user = Users(
            tg_user_id=tg_user_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)
        return new_user
