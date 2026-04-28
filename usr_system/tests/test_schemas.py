"""Test schemas."""

import pytest
from schemas import UserCreate, UserResponse


def test_user_create_schema():
    """Test UserCreate schema."""
    user_data = {
        "username": "testuser",
        "password": "test_password_123"
    }

    user = UserCreate(**user_data)
    assert user.username == "testuser"
    assert user.password == "test_password_123"


def test_user_create_schema_validation():
    """Test UserCreate schema validation."""
    # Missing required fields should raise error
    with pytest.raises(Exception):
        UserCreate(username="testuser")  # Missing password

    with pytest.raises(Exception):
        UserCreate(password="test_password")  # Missing username


def test_user_response_schema():
    """Test UserResponse schema."""
    user_data = {
        "id": 1,
        "username": "testuser",
        "is_admin": False,
        "is_active": True
    }

    user = UserResponse(**user_data)
    assert user.id == 1
    assert user.username == "testuser"
    assert user.is_admin is False
    assert user.is_active is True
