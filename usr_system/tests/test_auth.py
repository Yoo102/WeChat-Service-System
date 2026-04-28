"""Test authentication module."""

import pytest
from auth import hash_password, verify_password, generate_api_key


def test_hash_password():
    """Test password hashing."""
    password = "test_password_123"
    hashed = hash_password(password)

    # Hash should not be the same as password
    assert hashed != password
    # Hash should be a string
    assert isinstance(hashed, str)
    # Hash should have reasonable length
    assert len(hashed) > 20


def test_verify_password():
    """Test password verification."""
    password = "test_password_123"
    hashed = hash_password(password)

    # Correct password should verify
    assert verify_password(password, hashed) is True
    # Wrong password should not verify
    assert verify_password("wrong_password", hashed) is False


def test_verify_password_case_sensitive():
    """Test that password verification is case sensitive."""
    password = "TestPassword123"
    hashed = hash_password(password)

    # Different case should not verify
    assert verify_password("testpassword123", hashed) is False


def test_generate_api_key():
    """Test API key generation."""
    key1 = generate_api_key()
    key2 = generate_api_key()

    # Keys should be strings
    assert isinstance(key1, str)
    assert isinstance(key2, str)

    # Keys should have reasonable length
    assert len(key1) > 20
    assert len(key2) > 20

    # Keys should be unique
    assert key1 != key2

    # Keys should be alphanumeric
    assert key1.replace("_", "").replace("-", "").isalnum()
    assert key2.replace("_", "").replace("-", "").isalnum()
