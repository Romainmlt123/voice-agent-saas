"""
Unit tests for API routes.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

from app.main import app
from app.core.database import Base, get_db
from app.models.business import BusinessProfile

# Test database (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for tests."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Setup test database."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """Get database session for tests."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


class TestHealthRoutes:
    """Test health check endpoints."""

    def test_root_health_check(self):
        """Test root endpoint returns healthy status."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "voice-agent-saas"
        assert "timestamp" in data

    def test_detailed_health_check(self):
        """Test detailed health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "checks" in data
        assert "database" in data["checks"]


class TestAdminRoutes:
    """Test admin API endpoints."""

    @pytest.fixture(autouse=True)
    def mock_admin_key(self):
        """Mock admin API key for tests."""
        with patch("app.core.config.settings.admin_api_key", "test-admin-key"):
            yield

    def test_create_business_profile_unauthorized(self):
        """Test creating business profile without auth fails."""
        response = client.post("/admin/business", json={})
        assert response.status_code == 401

    def test_create_business_profile_success(self, db_session):
        """Test successfully creating a business profile."""
        headers = {"Authorization": "Bearer test-admin-key"}
        payload = {
            "business_name": "Test Restaurant",
            "phone_number": "+33123456789",
            "voice_id": "21m00Tcm4TlvDq8ikWAM",
            "system_prompt": "Tu es un assistant de restaurant.",
            "context": {
                "type": "restaurant",
                "hours": "12h-22h",
                "services": "Restaurant français",
                "booking": True,
            },
        }

        response = client.post("/admin/business", json=payload, headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["business_name"] == "Test Restaurant"
        assert data["phone_number"] == "+33123456789"
        assert "id" in data

    def test_list_business_profiles(self, db_session):
        """Test listing business profiles."""
        headers = {"Authorization": "Bearer test-admin-key"}
        response = client.get("/admin/business", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_business_profile_not_found(self):
        """Test getting non-existent business profile."""
        headers = {"Authorization": "Bearer test-admin-key"}
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/admin/business/{fake_id}", headers=headers)
        assert response.status_code == 404


class TestTwilioRoutes:
    """Test Twilio webhook endpoints."""

    def test_webhook_no_business_profile(self):
        """Test webhook with unknown phone number."""
        form_data = {
            "CallSid": "CA1234567890",
            "From": "+33987654321",
            "To": "+33000000000",  # Not in database
        }

        response = client.post("/twilio/webhook", data=form_data)
        assert response.status_code == 200
        assert "Désolé" in response.text or "pas disponible" in response.text

    @patch("app.routes.twilio.pipecat_service")
    def test_webhook_with_business_profile(self, mock_pipecat, db_session):
        """Test webhook with valid business profile."""
        # Create test business profile
        profile = BusinessProfile(
            business_name="Test Business",
            phone_number="+33111222333",
            voice_id="test-voice",
            system_prompt="Test prompt",
            context={},
            active=True,
        )
        db_session.add(profile)
        db_session.commit()

        form_data = {
            "CallSid": "CA9876543210",
            "From": "+33987654321",
            "To": "+33111222333",
        }

        response = client.post("/twilio/webhook", data=form_data)
        assert response.status_code == 200
        assert "Connect" in response.text or "Stream" in response.text
