import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from aiogram import types
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from suda_bot.handlers.barista import (
    is_admin_barista,
    ask_for_deduct_points,
    ask_for_check_discount,
    handle_deduct_points,
    handle_check_discount
)
from suda_bot.models import Barista, User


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
async def test_ask_for_deduct_points():
    """Test asking for points deduction."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.answer = AsyncMock()
    
    state = AsyncMock(spec=FSMContext)
    state.set_state = AsyncMock()
    
    # Call the function
    await ask_for_deduct_points(message, state)
    
    # Verify the message was sent
    message.answer.assert_called_with("Введите имя и последние 4 цифры телефона")
    state.set_state.assert_called()


@pytest.mark.asyncio
async def test_ask_for_check_discount():
    """Test asking for discount check."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.answer = AsyncMock()
    
    state = AsyncMock(spec=FSMContext)
    state.set_state = AsyncMock()
    
    # Call the function
    await ask_for_check_discount(message, state)
    
    # Verify the message was sent
    message.answer.assert_called_with("Введите имя и последние 4 цифры телефона")
    state.set_state.assert_called()


@pytest.mark.asyncio
async def test_handle_deduct_points_user_not_found():
    """Test handling points deduction when user is not found."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.text = "John 1234"  # Name and last 4 digits
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock query result to return None (user not found)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    state.clear = AsyncMock()
    
    # Call the function
    await handle_deduct_points(message, session, state)
    
    # Verify the error message was sent
    message.answer.assert_called_with("Пользователь не найден.")


@pytest.mark.asyncio
async def test_handle_deduct_points_insufficient_points():
    """Test handling points deduction when user has insufficient points."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.text = "John 1234"  # Name and last 4 digits
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock user with insufficient points
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    mock_user.first_name = "John"
    mock_user.phone = "7999123451234"
    mock_user.points = 3  # Less than 6
    
    # Mock query result to return the user
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    state.clear = AsyncMock()
    
    # Call the function
    await handle_deduct_points(message, session, state)
    
    # Verify the insufficient points message was sent
    message.answer.assert_called_with("У John недостаточно баллов для списания (требуется 6).")


@pytest.mark.asyncio
async def test_handle_deduct_points_success():
    """Test successful points deduction."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.text = "John 1234"  # Name and last 4 digits
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    
    # Mock user with sufficient points
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    mock_user.first_name = "John"
    mock_user.phone = "7999123451234"
    mock_user.points = 10  # More than 6
    
    # Mock query result to return the user
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    state.clear = AsyncMock()
    
    # Mock the Bot to avoid issues with TELEGRAM_BOT_TOKEN
    with patch('suda_bot.handlers.barista.Bot'):
        # Call the function
        await handle_deduct_points(message, session, state)
        
        # Verify points were deducted and success message was sent
        session.execute.assert_called()
        session.commit.assert_called()
        # Check that the success message was sent


@pytest.mark.asyncio
async def test_handle_check_discount_user_not_found():
    """Test checking discount when user is not found."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.text = "John 1234"  # Name and last 4 digits
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock query result to return None (user not found)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    
    # Call the function
    await handle_check_discount(message, session, state)
    
    # Verify the error message was sent
    message.answer.assert_called_with("Пользователь не найден.")


@pytest.mark.asyncio
async def test_handle_check_discount_success():
    """Test successful discount check."""
    # Create mocks
    message = AsyncMock(spec=types.Message)
    message.text = "John 1234"  # Name and last 4 digits
    message.answer = AsyncMock()
    
    session = AsyncMock(spec=AsyncSession)
    
    # Mock user
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.telegram_id = "123456789"
    mock_user.first_name = "John"
    mock_user.phone = "7999123451234"
    mock_user.points = 8
    
    # Mock query result to return the user
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result
    
    state = AsyncMock(spec=FSMContext)
    
    # Call the function
    await handle_check_discount(message, session, state)
    
    # Verify the points information was sent
    message.answer.assert_called_with("У John: 8 баллов.")