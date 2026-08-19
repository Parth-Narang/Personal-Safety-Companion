"""Unit tests for Google Gemini AI context engine and silent distress NLP classifier."""

from app.models.schemas import (
    RiskAnalysisRequest,
    DistressCheckRequest,
    TransportVerifyRequest,
    TransportMode,
    RiskLevel
)
from app.services.gemini_service import GeminiContextEngine


def test_route_risk_heuristic_and_evaluation():
    """Verify route risk analysis categorizes danger correctly."""
    engine = GeminiContextEngine()
    
    # High risk query (walking at night in isolated dark area)
    req_high = RiskAnalysisRequest(
        origin_name="Late Lab",
        destination_name="Dorm",
        transport_mode=TransportMode.WALKING,
        neighborhood_context="dark isolated alleyways alone"
    )
    res_high = engine._heuristic_route_risk(req_high)
    assert res_high.risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)
    assert res_high.recommended_check_in_frequency_minutes <= 10
    assert len(res_high.key_vulnerabilities) > 0


def test_silent_distress_safeword_detection():
    """Verify custom stealth safeword triggers immediate 99% confidence distress flag."""
    engine = GeminiContextEngine()

    req = DistressCheckRequest(
        user_message="Hey, I am just eating some green apples at the stop.",
        custom_safe_word="green apples"
    )
    res = engine.classify_distress_message(req)

    assert res.distress_detected is True
    assert res.classification_category == "CODED_SAFEWORD"
    assert res.extracted_urgency == "CRITICAL"
    assert res.suggested_silent_action == "SILENT_SOS_TRIGGERED"


def test_silent_distress_panic_keywords():
    """Verify heuristic classifier catches explicit panic terms."""
    engine = GeminiContextEngine()

    req = DistressCheckRequest(
        user_message="Someone is following me and I feel scared please help"
    )
    res = engine.classify_distress_message(req)

    assert res.distress_detected is True
    assert res.classification_category == "EXPLICIT_PANIC"
    assert res.extracted_urgency == "CRITICAL"


def test_transport_verification():
    """Verify vehicle details verification and tamper-proof security token generation."""
    engine = GeminiContextEngine()

    req = TransportVerifyRequest(
        driver_name="Robert K.",
        license_plate="8XYZ123",
        vehicle_model="Toyota Prius",
        vehicle_color="Silver",
        booking_service_name="Uber"
    )
    res = engine.verify_transport_details(req)

    assert res.verification_status == "VERIFIED"
    assert res.tamper_proof_token.startswith("AGN-VRF-")
    assert len(res.safety_checklist) >= 3
