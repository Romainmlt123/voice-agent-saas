"""Tests module initialization."""

import pytest


@pytest.fixture(scope="session")
def test_app():
    """Create test application instance."""
    from app.main import app
    return app
