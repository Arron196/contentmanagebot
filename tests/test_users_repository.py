from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from tg_learning_bot.app.core.repositories.users import UsersRepository
from tg_learning_bot.app.db.models import Users


@pytest.mark.asyncio
async def test_create_and_update_user(session: AsyncSession) -> None:
    repo = UsersRepository(session)

    created = await repo.create_or_update(12345, "tester", "First", None)
    assert isinstance(created, Users)
    assert created.username == "tester"

    updated = await repo.create_or_update(12345, "tester2", "Updated", "Last")
    assert updated.username == "tester2"
    assert updated.first_name == "Updated"
    assert updated.last_name == "Last"

    fetched = await repo.get_by_tg_user_id(12345)
    assert fetched is not None
    assert fetched.id == created.id
