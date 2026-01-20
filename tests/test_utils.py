import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from suda_bot.utils import generate_numeric_code, cleanup_old_codes_for_user, get_or_create_daily_code
from suda_bot.models import DailyCode


@pytest.mark.asyncio
async def test_generate_numeric_code():
    """Test generating a 6-digit numeric code."""
    code = generate_numeric_code()
    
    # Check that it's 6 digits
    assert len(code) == 6
    
    # Check that it contains only digits
    assert code.isdigit()
    
    # Test multiple times to ensure randomness
    codes = [generate_numeric_code() for _ in range(10)]
    assert all(len(c) == 6 and c.isdigit() for c in codes)


@pytest.mark.asyncio
async def test_cleanup_old_codes_for_user():
    """Test cleaning up old unused codes for a user."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the execute method to track calls
    await cleanup_old_codes_for_user(session, 123)
    
    # Check that the session.execute was called with the expected query
    session.execute.assert_called_once()
    args, kwargs = session.execute.call_args
    # We can't easily check the exact query due to SQLAlchemy internals, 
    # but we can check that execute was called


@pytest.mark.asyncio
async def test_get_or_create_daily_code_existing():
    """Test getting an existing daily code."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query to return an existing code
    mock_result = MagicMock()
    mock_code_entry = MagicMock()
    mock_code_entry.code = "123456"
    mock_code_entry.user_id = 123
    mock_code_entry.date = datetime.now()
    mock_code_entry.is_used = False
    mock_result.scalar_one_or_none.return_value = mock_code_entry
    
    session.execute.return_value = mock_result
    
    # Call the function
    result = await get_or_create_daily_code(session, 123)
    
    # Verify the result
    assert result == mock_code_entry
    session.execute.assert_called_once()


@pytest.mark.asyncio
async def test_get_or_create_daily_code_new():
    """Test creating a new daily code when none exists."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query to return None (no existing code)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    # Call the function
    result = await get_or_create_daily_code(session, 123)
    
    # Since we're mocking, we expect the function to create a new DailyCode object
    # The exact behavior depends on how the function works internally
    # This test ensures the flow for creating a new code is covered
    session.execute.assert_called_once()
    session.add.assert_called()  # Should call session.add with the new code
    session.commit.assert_called()  # Should commit the transaction