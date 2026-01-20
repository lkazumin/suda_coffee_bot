import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from unittest.mock import AsyncMock

from suda_bot.models import Base, User, DailyCode, Barista


@pytest.fixture
def engine():
    """Create an in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def session(engine):
    """Create a test session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.mark.asyncio
async def test_user_model():
    """Test User model creation and properties."""
    user = User(
        telegram_id="123456789",
        first_name="John",
        phone="79991234567",
        points=10
    )
    
    assert user.telegram_id == "123456789"
    assert user.first_name == "John"
    assert user.phone == "79991234567"
    assert user.points == 10
    assert user.last_check_in is None


@pytest.mark.asyncio
async def test_daily_code_model():
    """Test DailyCode model creation and properties."""
    daily_code = DailyCode(
        code="123456",
        user_id=1,
        is_used=False
    )
    
    assert daily_code.code == "123456"
    assert daily_code.user_id == 1
    assert daily_code.is_used is False


@pytest.mark.asyncio
async def test_barista_model():
    """Test Barista model creation and properties."""
    barista = Barista(
        telegram_id="987654321",
        is_admin=True
    )
    
    assert barista.telegram_id == "987654321"
    assert barista.is_admin is True


@pytest.mark.asyncio
async def test_user_creation_in_db(session):
    """Test creating a user in the database."""
    user = User(
        telegram_id="123456789",
        first_name="Test User",
        phone="79991234567"
    )
    
    session.add(user)
    session.commit()
    session.refresh(user)
    
    assert user.id is not None
    assert user.telegram_id == "123456789"
    assert user.first_name == "Test User"


@pytest.mark.asyncio
async def test_daily_code_creation_in_db(session):
    """Test creating a daily code in the database."""
    from datetime import datetime
    daily_code = DailyCode(
        code="654321",
        user_id=1,
        date=datetime.now(),
        is_used=True
    )
    
    session.add(daily_code)
    session.commit()
    session.refresh(daily_code)
    
    assert daily_code.id is not None
    assert daily_code.code == "654321"
    assert daily_code.is_used is True


@pytest.mark.asyncio
async def test_barista_creation_in_db(session):
    """Test creating a barista in the database."""
    barista = Barista(
        telegram_id="987654321",
        is_admin=False
    )
    
    session.add(barista)
    session.commit()
    session.refresh(barista)
    
    assert barista.id is not None
    assert barista.telegram_id == "987654321"
    assert barista.is_admin is False