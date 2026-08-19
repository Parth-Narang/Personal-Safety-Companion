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
    """Standard valid journey creation request fixture."""
    return JourneyCreateRequest(
        user_id="test_student_01",
        origin_name="Campus Dormitory A",
        origin_coords=GPSCoordinate(latitude=37.7749, longitude=-122.4194),
        destination_name="Downtown Metro Hub",
        destination_coords=GPSCoordinate(latitude=37.7833, longitude=-122.4167),
        transport_mode=TransportMode.CAB_RIDESHARE,
        transport_details="Uber Silver Prius - Plate #5ABC123",
        estimated_duration_minutes=25,
        check_in_interval_minutes=15,
        custom_safe_word="pineapple",
        emergency_contacts=[
            EmergencyContact(name="Mom", phone="+1-555-0101", relation="Parent"),
            EmergencyContact(name="Security Desk", phone="+1-555-0199", relation="Campus Security")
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
