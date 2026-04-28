"""Test database models."""

import pytest
from models import User


def test_user_model_creation():
    """Test User model creation."""
    user = User(
        username="testuser",
        password_hash="hashed_password",
        api_key="test_api_key_123",
        is_admin=False,
        is_active=True
    )

    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"
    assert user.api_key == "test_api_key_123"
    assert user.is_admin is False
    assert user.is_active is True


def test_user_model_defaults():
    """Test User model default values."""
    user = User(
        username="testuser",
        password_hash="hashed_password",
        api_key="test_api_key_123"
    )

    # Check defaults
    assert user.is_admin is False
    assert user.is_active is True


def test_user_model_admin():
    """Test User model with admin flag."""
    admin_user = User(
        username="admin",
        password_hash="hashed_password",
        api_key="admin_api_key",
        is_admin=True,
        is_active=True
    )

    assert admin_user.is_admin is True
    assert admin_user.username == "admin"


def test_user_model_inactive():
    """Test User model with inactive status."""
    inactive_user = User(
        username="inactive",
        password_hash="hashed_password",
        api_key="inactive_api_key",
        is_active=False
    )

    assert inactive_user.is_active is False
