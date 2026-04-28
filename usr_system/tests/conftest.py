"""Test configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def admin_headers():
    """Create admin headers for testing."""
    return {
        "X-API-Key": "test-api-key",
        "Content-Type": "application/json"
    }
