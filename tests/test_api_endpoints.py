"""Integration tests for all FastAPI REST endpoints."""

import pytest


def test_health_check_endpoints(client):
    """Verify health probes return 200 OK for Cloud Run orchestrator."""
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    res_api = client.get("/api/health")
    assert res_api.status_code == 200
    assert res_api.json()["status"] == "healthy"


def test_journey_lifecycle_api(client):
    """Verify journey start, location update, check-in, and completion flow."""
    # 1. Start journey
    start_payload = {
        "user_id": "test_user_42",
        "origin_name": "Library",
        "origin_coords": {"latitude": 37.7749, "longitude": -122.4194},
        "destination_name": "Dormitory",
        "destination_coords": {"latitude": 37.7800, "longitude": -122.4100},
        "transport_mode": "WALKING",
        "check_in_interval_minutes": 10,
        "custom_safe_word": "blueberry"
    }
    res = client.post("/api/journey/start", json=start_payload)
    assert res.status_code == 201
    journey = res.json()
    journey_id = journey["journey_id"]
    assert journey["status"] == "ACTIVE"
    assert journey["escalation_state"] == "ACTIVE_SAFE"

    # 2. Get journey status
    res_get = client.get(f"/api/journey/{journey_id}")
    assert res_get.status_code == 200
    assert res_get.json()["journey_id"] == journey_id

    # 3. Stream location update
    loc_payload = {
        "journey_id": journey_id,
        "coordinate": {"latitude": 37.7760, "longitude": -122.4180},
        "speed_kmh": 4.5,
        "battery_level_percent": 95
    }
    res_loc = client.post("/api/journey/location", json=loc_payload)
    assert res_loc.status_code == 200
    assert res_loc.json()["breadcrumbs_count"] >= 2

    # 4. Check-in
    res_checkin = client.post("/api/journey/check-in", json={"journey_id": journey_id})
    assert res_checkin.status_code == 200
    assert res_checkin.json()["escalation_state"] == "ACTIVE_SAFE"

    # 5. Complete journey
    res_comp = client.post(f"/api/journey/{journey_id}/complete")
    assert res_comp.status_code == 200
    assert res_comp.json()["status"] == "COMPLETED"
    assert res_comp.json()["escalation_state"] == "RESOLVED"


def test_sos_panic_api(client):
    """Verify manual panic dispatch API."""
    sos_payload = {
        "user_id": "test_user_sos",
        "trigger_type": "MANUAL_PANIC",
        "current_coords": {"latitude": 37.7749, "longitude": -122.4194},
        "distress_note": "Need immediate assistance at gate 3"
    }
    res = client.post("/api/sos/panic", json=sos_payload)
    assert res.status_code == 201
    data = res.json()
    assert data["alert_id"].startswith("sos_")
    assert len(data["recipients_notified"]) > 0

    # Retrieve alert list
    res_list = client.get("/api/sos/alerts")
    assert res_list.status_code == 200
    assert len(res_list.json()) > 0


def test_gemini_ai_endpoints(client):
    """Verify AI risk analysis, distress check, cab verification, and chat."""
    # Risk analysis
    risk_payload = {
        "origin_name": "Station",
        "destination_name": "Residence",
        "transport_mode": "CAB_RIDESHARE"
    }
    res_risk = client.post("/api/ai/risk-analysis", json=risk_payload)
    assert res_risk.status_code == 200
    assert res_risk.json()["risk_level"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL")

    # Distress check
    distress_payload = {
        "user_message": "Just taking the usual road home.",
        "custom_safe_word": "peaches"
    }
    res_distress = client.post("/api/ai/distress-check", json=distress_payload)
    assert res_distress.status_code == 200
    assert "distress_detected" in res_distress.json()

    # Transport verify
    cab_payload = {
        "driver_name": "Dave",
        "license_plate": "6XYZ999",
        "vehicle_model": "Camry"
    }
    res_cab = client.post("/api/ai/verify-transport", json=cab_payload)
    assert res_cab.status_code == 200
    assert res_cab.json()["tamper_proof_token"].startswith("AGN-VRF-")

    # AI Chat
    chat_payload = {
        "message": "What is the safest way to walk home tonight?"
    }
    res_chat = client.post("/api/ai/chat", json=chat_payload)
    assert res_chat.status_code == 200
    assert len(res_chat.json()["reply"]) > 0


def test_hazard_endpoints(client):
    """Verify community hazard reporting and spatial radius query."""
    # Report hazard
    hazard_payload = {
        "hazard_type": "POOR_LIGHTING",
        "latitude": 37.7750,
        "longitude": -122.4180,
        "description": "Street lamp outage on 4th Ave"
    }
    res_rep = client.post("/api/hazards/report", json=hazard_payload)
    assert res_rep.status_code == 201
    assert res_rep.json()["hazard_id"].startswith("hz_")

    # Query nearby
    query_payload = {
        "latitude": 37.7750,
        "longitude": -122.4180,
        "radius_km": 5.0
    }
    res_near = client.post("/api/hazards/nearby", json=query_payload)
    assert res_near.status_code == 200
    assert len(res_near.json()) >= 1
