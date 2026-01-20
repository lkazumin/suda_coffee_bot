import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool

from suda_bot.models import Base


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def engine():
    """Create an in-memory SQLite engine for testing."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    return engine


@pytest.fixture
async def async_session(engine):
    """Create an async test session."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session_local = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_local() as session:
        yield session


@pytest.fixture
def mock_message():
    """Create a mock message object."""
    message = AsyncMock()
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.text = "test message"
    message.answer = AsyncMock()
    return message


@pytest.fixture
def mock_callback_query(mock_message):
    """Create a mock callback query object."""
    callback_query = AsyncMock()
    callback_query.message = mock_message
    callback_query.data = "test_data"
    callback_query.answer = AsyncMock()
    return callback_query


@pytest.fixture
def mock_state():
    """Create a mock FSM state object."""
    state = AsyncMock()
    state.set_state = AsyncMock()
    state.update_data = AsyncMock()
    state.get_data = AsyncMock(return_value={})
    state.clear = AsyncMock()
    state.get_state = AsyncMock(return_value=None)
    return state