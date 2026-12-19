import os
from datetime import datetime, timedelta

os.environ.setdefault("TELEGRAM_BOT_TOKEN", "test_token")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from suda_bot.database import Base
from suda_bot.models import DailyCode
from suda_bot.utils import (
    cleanup_old_codes_for_user,
    generate_numeric_code,
    get_or_create_daily_code,
)


@pytest.fixture
async def session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as db_session:
        yield db_session

    await engine.dispose()


def test_generate_numeric_code_format():
    for _ in range(100):
        code = generate_numeric_code()
        assert len(code) == 6
        assert code.isdigit()


async def test_get_or_create_daily_code_is_idempotent(session):
    first = await get_or_create_daily_code(session, user_id=1)
    second = await get_or_create_daily_code(session, user_id=1)

    assert first.id == second.id
    assert first.code == second.code
    count = await session.scalar(
        select(func.count()).select_from(DailyCode).where(DailyCode.user_id == 1)
    )
    assert count == 1


async def test_cleanup_removes_only_old_codes_for_target_user(session):
    old_date = datetime.now() - timedelta(days=2)
    session.add_all([
        DailyCode(code="000001", user_id=1, date=old_date, is_used=False),
        DailyCode(code="000002", user_id=2, date=old_date, is_used=False),
        DailyCode(code="000003", user_id=1, date=datetime.now(), is_used=False),
    ])
    await session.commit()

    await cleanup_old_codes_for_user(session, user_id=1)
    remaining = (await session.execute(
        select(DailyCode.code).order_by(DailyCode.code)
    )).scalars().all()

    assert remaining == ["000002", "000003"]
