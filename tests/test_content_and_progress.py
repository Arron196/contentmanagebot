from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from tg_learning_bot.app.core.services.content_service import ContentService
from tg_learning_bot.app.core.services.progress_service import ProgressService
from tg_learning_bot.app.db.models import Contents, Projects, Series, Users


async def _create_content_fixture(session: AsyncSession) -> tuple[Projects, Users, Series, list[Contents]]:
    project = Projects(name="Project", is_default=True)
    session.add(project)
    await session.commit()
    await session.refresh(project)

    user = Users(tg_user_id=888, username="reader", first_name="Reader", last_name=None)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    series = Series(project_id=project.id, title="系列 A", description=None, is_active=True)
    session.add(series)
    await session.commit()
    await session.refresh(series)

    contents = [
        Contents(project_id=project.id, series_id=series.id, index=i, title=f"章节 {i}")
        for i in range(1, 4)
    ]
    session.add_all(contents)
    await session.commit()
    for content in contents:
        await session.refresh(content)
    return project, user, series, contents


@pytest.mark.asyncio
async def test_content_and_progress_flow(session_factory: async_sessionmaker[AsyncSession]) -> None:
    content_service = ContentService(session_factory)
    progress_service = ProgressService(session_factory)

    async with session_factory() as session:
        project, user, series, contents = await _create_content_fixture(session)

    series_list = await content_service.list_series(project.id)
    assert len(series_list) == 1

    list_page = await content_service.list_contents(series.id, offset=0, limit=2)
    assert [c.title for c in list_page] == ["章节 1", "章节 2"]
    assert await content_service.count_contents(series.id) == 3

    first_content = list_page[0]
    fetched = await content_service.get_content(first_content.id)
    assert fetched is not None and fetched.title == first_content.title

    await progress_service.mark_read(project.id, user.id, first_content.id)
    recent = await progress_service.get_recent(user.id)
    assert recent is not None
    assert recent.content_id == first_content.id

    next_content = await progress_service.get_next_content(user.id, first_content)
    assert next_content is not None
    assert next_content.index == 2
