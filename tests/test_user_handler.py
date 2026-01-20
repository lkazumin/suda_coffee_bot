import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime
from aiogram import types
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from suda_bot.handlers.user import (
    user_router, 
    cmd_start, 
    request_code, 
    show_discount, 
    handle_code_from_client,
    is_barista,
    is_admin_barista
)
from suda_bot.models import User, DailyCode, Barista


@pytest.mark.asyncio
async def test_is_admin_barista_true():
    """Test that is_admin_barista returns True for admin barista."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query
    mock_result = MagicMock()
    mock_barista = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_barista
    session.execute.return_value = mock_result
    
    result = await is_admin_barista("123456", session)
    
    assert result is True
    session.execute.assert_called_once()


@pytest.mark.asyncio
async def test_is_admin_barista_false():
    """Test that is_admin_barista returns False for non-admin barista."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query to return None
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    result = await is_admin_barista("123456", session)
    
    assert result is False


@pytest.mark.asyncio
async def test_is_barista_true():
    """Test that is_barista returns True for a barista."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query
    mock_result = MagicMock()
    mock_barista = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_barista
    session.execute.return_value = mock_result
    
    result = await is_barista("123456", session)
    
    assert result is True


@pytest.mark.asyncio
async def test_is_barista_false():
    """Test that is_barista returns False for non-barista."""
    # Create a mock session
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the result of the query to return None
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    result = await is_barista("123456", session)
    
    assert result is False


@pytest.mark.asyncio
async def test_cmd_start_user_not_registered():
    """Test /start command for unregistered user."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the query result to return None (user not found)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    
    # Call the function
    await cmd_start(message, session, state)
    
    # Verify the message was sent
    message.answer.assert_called()


@pytest.mark.asyncio
async def test_cmd_start_user_registered():
    """Test /start command for registered user."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock a user object
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    
    # Mock the query result to return the user
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    
    # Call the function
    await cmd_start(message, session, state)
    
    # Verify the message was sent with main menu
    message.answer.assert_called()


@pytest.mark.asyncio
async def test_show_discount_user_exists():
    """Test showing discount points for existing user."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock a user object with points
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    mock_user.points = 5
    
    # Mock the query result
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result
    
    # Call the function
    await show_discount(message, session)
    
    # Verify the message was sent with the correct points
    message.answer.assert_called_with("У вас баллов:5")


@pytest.mark.asyncio
async def test_show_discount_user_not_found():
    """Test showing discount points for non-existing user."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the query result to return None
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    # Call the function
    await show_discount(message, session)
    
    # Verify the message was sent with registration prompt
    message.answer.assert_called_with("Сначала зарегистрируйтесь используя /start")


@pytest.mark.asyncio
async def test_request_code_user_not_registered():
    """Test requesting code for unregistered user."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock the query result to return None (user not found)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    # Call the function
    await request_code(message, session)
    
    # Verify the message was sent with registration prompt
    message.answer.assert_called_with("Сначала зарегистрируйтесь используя /start")


@pytest.mark.asyncio
async def test_handle_code_from_client_valid_code():
    """Test handling a valid code from client."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.text = "123456"  # Valid 6-digit code
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock user
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    mock_user.points = 5
    
    # Mock code entry
    mock_code = MagicMock()
    mock_code.id = 1
    mock_code.code = "123456"
    mock_code.user_id = 1
    mock_code.is_used = False
    
    # Set up query results - we need to mock the specific queries that are executed
    def mock_execute_side_effect(query):
        # Determine which query is being executed based on query type
        query_str = str(query)
        if 'users' in query_str.lower():
            user_result = MagicMock()
            user_result.scalar_one_or_none.return_value = mock_user
            return user_result
        elif 'daily_codes' in query_str.lower():
            code_result = MagicMock()
            code_result.scalar_one_or_none.return_value = mock_code
            return code_result
        else:
            # Return a generic result for update queries
            return MagicMock()
    
    session.execute.side_effect = mock_execute_side_effect
    session.commit = AsyncMock()  # Track if commit was called
    
    state = AsyncMock(spec=FSMContext)
    state.get_state.return_value = None  # Not in FSM state for entering code
    
    # Mock the Bot to avoid issues with TELEGRAM_BOT_TOKEN
    with patch('suda_bot.handlers.user.Bot'):
        # Call the function
        await handle_code_from_client(message, session, state)
        
        # Verify the session methods were called (update user points, mark code as used)
        assert session.execute.called  # At least one execute call
        assert session.commit.called  # Commit should be called after updates
        
        # Verify the message was sent to the user
        message.answer.assert_called()


@pytest.mark.asyncio
async def test_handle_code_from_client_invalid_code():
    """Test handling an invalid code from client."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.from_user = MagicMock()
    message.from_user.id = "123456789"
    message.text = "123456"  # Code to check
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock user
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    
    # Mock code result as None (code not found)
    user_result = MagicMock()
    user_result.scalar_one_or_none.return_value = mock_user
    
    code_result = MagicMock()
    code_result.scalar_one_or_none.return_value = None  # Code not found in DB
    
    # Configure session.execute to return different results based on the query
    def mock_execute_side_effect(query):
        if "SELECT.*User" in str(query) or hasattr(query, '__str__') and 'users' in str(query):
            return user_result
        else:
            return code_result
    
    session.execute.side_effect = mock_execute_side_effect
    
    state = AsyncMock(spec=FSMContext)
    state.get_state.return_value = None  # Not in FSM state for entering code
    
    # Call the function
    await handle_code_from_client(message, session, state)
    
    # Verify the error message was sent
    message.answer.assert_called_with("Неверный или уже использованный код")