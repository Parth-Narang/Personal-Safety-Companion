"""Unit tests for Google Gemini AI context engine and silent distress NLP classifier (India Edition)."""

from app.models.schemas import (
    RiskAnalysisRequest,
    DistressCheckRequest,
    TransportVerifyRequest,
    TransportMode,
    RiskLevel
)
from app.services.gemini_service import GeminiContextEngine, INDIAN_VEHICLE_PLATE_REGEX


def test_route_risk_heuristic_and_evaluation():
    """Verify route risk analysis categorizes danger correctly for Indian transit."""
    engine = GeminiContextEngine()
    
    # High risk query (walking at night in isolated dark area in Delhi)
    req_high = RiskAnalysisRequest(
        origin_name="North Campus Metro",
        destination_name="Hostel Gate 2",
        transport_mode=TransportMode.WALKING,
        neighborhood_context="dark sunsan isolated alleyways alone"
    )
    res_high = engine._heuristic_route_risk(req_high)
    assert res_high.risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)
    assert res_high.recommended_check_in_frequency_minutes <= 10
    assert len(res_high.key_vulnerabilities) > 0


def test_silent_distress_cultural_safeword():
    """Verify cultural stealth safewords (e.g. 'chai peete hain') trigger critical alert."""
    engine = GeminiContextEngine()

    req = DistressCheckRequest(
        user_message="Hey dost, sham ko chai peete hain na sath me.",
        custom_safe_word="chai peete hain"
    )
    res = engine.classify_distress_message(req)

    assert res.distress_detected is True
    assert res.classification_category == "CODED_SAFEWORD"
    assert res.extracted_urgency == "CRITICAL"
    assert res.suggested_silent_action == "SILENT_SOS_TRIGGERED"


def test_hinglish_panic_keywords():
    """Verify heuristic classifier catches Hinglish panic phrases."""
    engine = GeminiContextEngine()

    req = DistressCheckRequest(
        user_message="bhaiya gaadi roko please bachao mujhe"
    )
    res = engine.classify_distress_message(req)

    assert res.distress_detected is True
    assert res.classification_category == "EXPLICIT_PANIC"
    assert res.extracted_urgency == "CRITICAL"


def test_hinglish_coercion_duress_phrases():
    """Verify subtle coercion in Hinglish (e.g. wrong route / sunsan rasta) is flagged."""
    engine = GeminiContextEngine()

    # Case 1: Driver taking wrong route
    req_route = DistressCheckRequest(
        user_message="bhaiya galat rasta le rahe hain aur baat nahi sun rahe"
    )
    res_route = engine.classify_distress_message(req_route)
    assert res_route.distress_detected is True
    assert res_route.classification_category == "COERCION_UNDER_DURESS"
    assert res_route.extracted_urgency == "HIGH"

    # Case 2: Isolated stretch note
    req_sunsan = DistressCheckRequest(
        user_message="ye rasta bohot sunsan hai ajeeb lag raha hai"
    )
    res_sunsan = engine.classify_distress_message(req_sunsan)
    assert res_sunsan.distress_detected is True
    assert res_sunsan.classification_category == "COERCION_UNDER_DURESS"


def test_indian_vehicle_plate_regex_and_verification():
    """Verify standard Indian RTO registration plate regex and verification token."""
    engine = GeminiContextEngine()

    # Valid Delhi / Haryana / Maharashtra / Karnataka plates
    valid_plates = ["DL 01 AB 1234", "HR 26 DQ 5555", "MH 12 CD 5678", "KA 03 AA 9999", "UP 16 Z 0001"]
    for plate in valid_plates:
        assert bool(INDIAN_VEHICLE_PLATE_REGEX.match(plate)) is True

    # Invalid plate
    assert bool(INDIAN_VEHICLE_PLATE_REGEX.match("INVALID_123")) is False

    req = TransportVerifyRequest(
        driver_name="Ramesh Kumar (Auto Badge #DL-4820)",
        license_plate="DL 1R TA 4820",
        vehicle_model="Bajaj CNG Auto-Rickshaw",
        vehicle_color="Green-Yellow",
        booking_service_name="Delhi Auto Service"
    )
    res = engine.verify_transport_details(req)

    assert res.verification_status == "VERIFIED"
    assert res.tamper_proof_token.startswith("IND-VRF-")
    assert len(res.safety_checklist) >= 3
