"""Pytest fixtures and configuration for offline test execution."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.main import app
from app.config import settings
from app.models.schemas import (
    JourneyCreateRequest,
    GPSCoordinate,
    TransportMode,
    EmergencyContact
)


@pytest.fixture
def client():
    """FastAPI TestClient fixture."""
    return TestClient(app)


@pytest.fixture
def sample_journey_request():
    """Standard valid journey creation request fixture for Indian commuter."""
    return JourneyCreateRequest(
        user_id="test_student_delhi",
        origin_name="North Campus Arts Faculty",
        origin_coords=GPSCoordinate(latitude=28.6890, longitude=77.2100),
        destination_name="Rajiv Chowk Metro Hub",
        destination_coords=GPSCoordinate(latitude=28.6330, longitude=77.2195),
        transport_mode=TransportMode.METRO_TRANSIT,
        transport_details="Delhi Metro Yellow Line / Auto DL 1R TA 4820",
        estimated_duration_minutes=25,
        check_in_interval_minutes=15,
        custom_safe_word="chai peete hain",
        emergency_contacts=[
            EmergencyContact(name="Mom", phone="+91-9876543210", relation="Parent"),
            EmergencyContact(name="ERSS 112 Desk", phone="112", relation="National Emergency")
        ]
    )


@pytest.fixture(autouse=True)
def mock_gemini_client():
    """Mock external Google Gemini API SDK so tests run 100% offline without credentials."""
    with patch("app.services.gemini_service._gemini_client") as mock_client:
        mock_response = MagicMock()
        mock_response.text = '{"risk_level": "LOW", "risk_score_percent": 15, "key_vulnerabilities": ["Transit delay"], "safe_recommendations": ["Keep phone charged"], "recommended_check_in_frequency_minutes": 15, "persona_guardian_message": "Safe travel route."}'
        mock_client.models.generate_content.return_value = mock_response
        yield mock_client
