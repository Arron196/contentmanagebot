"""用户业务逻辑。"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.repositories import UsersRepository
from tg_learning_bot.app.db.models import Users


class UsersService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def upsert_user(self, tg_user_id: int, username: str | None, first_name: str, last_name: str | None) -> Users:
        async with self.session_factory() as session:
            repo = UsersRepository(session)
            return await repo.create_or_update(tg_user_id, username, first_name, last_name)

    async def get_by_tg_id(self, tg_user_id: int) -> Users | None:
        async with self.session_factory() as session:
            repo = UsersRepository(session)
            return await repo.get_by_tg_user_id(tg_user_id)
