"""Integration tests for all FastAPI REST endpoints (India Edition)."""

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
    """Verify Indian commuter journey start, location update, check-in, and completion flow."""
    # 1. Start journey in Delhi
    start_payload = {
        "user_id": "test_user_delhi",
        "origin_name": "North Campus Arts Faculty",
        "origin_coords": {"latitude": 28.6890, "longitude": 77.2100},
        "destination_name": "Sector 14 Metro Station",
        "destination_coords": {"latitude": 28.6330, "longitude": 77.2195},
        "transport_mode": "CAB_OLA_UBER",
        "check_in_interval_minutes": 10,
        "custom_safe_word": "chai peete hain"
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
        "coordinate": {"latitude": 28.6800, "longitude": 77.2120},
        "speed_kmh": 28.5,
        "battery_level_percent": 90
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
    """Verify manual panic dispatch API with 112 ERSS and WhatsApp payload."""
    sos_payload = {
        "user_id": "test_user_delhi_sos",
        "trigger_type": "MANUAL_PANIC_112",
        "current_coords": {"latitude": 28.6304, "longitude": 77.2177},
        "distress_note": "Emergency in Connaught Place outer circle"
    }
    res = client.post("/api/sos/panic", json=sos_payload)
    assert res.status_code == 201
    data = res.json()
    assert data["alert_id"].startswith("sos_")
    assert len(data["recipients_notified"]) > 0
    assert "112" in data["national_emergency_helpline_112"]
    assert data["whatsapp_sos_payload"] is not None

    # Retrieve alert list
    res_list = client.get("/api/sos/alerts")
    assert res_list.status_code == 200
    assert len(res_list.json()) > 0


def test_gemini_ai_endpoints(client):
    """Verify AI risk analysis, Hinglish distress check, Indian vehicle verification, and chat."""
    # Risk analysis
    risk_payload = {
        "origin_name": "Rajiv Chowk Metro",
        "destination_name": "Noida Sector 62",
        "transport_mode": "CAB_OLA_UBER"
    }
    res_risk = client.post("/api/ai/risk-analysis", json=risk_payload)
    assert res_risk.status_code == 200
    assert res_risk.json()["risk_level"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL")

    # Hinglish distress check
    distress_payload = {
        "user_message": "Bhaiya galat rasta le rahe hain please madad karo",
        "custom_safe_word": "chai peete hain"
    }
    res_distress = client.post("/api/ai/distress-check", json=distress_payload)
    assert res_distress.status_code == 200
    assert res_distress.json()["distress_detected"] is True

    # Indian Vehicle verify
    cab_payload = {
        "driver_name": "Surender Singh",
        "license_plate": "DL 01 AB 1234",
        "vehicle_model": "Swift Dzire Commercial",
        "booking_service_name": "Ola Cabs"
    }
    res_cab = client.post("/api/ai/verify-transport", json=cab_payload)
    assert res_cab.status_code == 200
    assert res_cab.json()["tamper_proof_token"].startswith("IND-VRF-")

    # AI Chat with Hinglish persona & structured journey context
    chat_payload = {
        "message": "Is Rajiv Chowk to North Campus safe at 10 PM?",
        "journey_context": {
            "origin": "Rajiv Chowk Metro",
            "destination": "North Campus Hostel",
            "mode": "Metro"
        }
    }
    res_chat = client.post("/api/ai/chat", json=chat_payload)
    assert res_chat.status_code == 200
    assert len(res_chat.json()["reply"]) > 0
    assert "distress_detected" in res_chat.json()


def test_hazard_endpoints(client):
    """Verify Indian community hazard reporting, spatial radius query, and distance calculations."""
    # 1. Report community incident / hazard
    hazard_payload = {
        "hazard_type": "POOR_LIGHTING",
        "category": "HAZARD",
        "latitude": 28.6380,
        "longitude": 77.2220,
        "description": "Dimly lit underpass near railway crossing",
        "phone": "112"
    }
    res_rep = client.post("/api/hazards/report", json=hazard_payload)
    assert res_rep.status_code == 201
    assert res_rep.json()["hazard_id"].startswith("hz_")

    # 2. Query nearby reported hazards with dynamic distance calculation
    query_payload = {
        "latitude": 28.6304,
        "longitude": 77.2177,
        "radius_km": 5.0
    }
    res_near = client.post("/api/hazards/nearby", json=query_payload)
    assert res_near.status_code == 200
    hazards = res_near.json()
    assert len(hazards) >= 1
    assert "distance_km" in hazards[0]
    distances = [h["distance_km"] for h in hazards if h.get("distance_km") is not None]
    assert distances == sorted(distances)

    # 3. Retrieve master list of reported hazards
    res_all = client.get("/api/hazards")
    assert res_all.status_code == 200
    assert len(res_all.json()) >= 1


def test_places_autocomplete_endpoint(client):
    """Verify places autocomplete and geocoding proxy endpoint for Indian localities."""
    # 1. Query for Mahesh Nagar
    res = client.get("/api/places/autocomplete?query=mahesh%20nagar&lat=28.6304&lon=77.2177")
    assert res.status_code == 200
    places = res.json()
    assert len(places) >= 1
    assert "title" in places[0]
    assert "latitude" in places[0]
    assert "longitude" in places[0]
    assert "full_address" in places[0]

    # 2. Query for Sector 17
    res_sec = client.get("/api/places/autocomplete?query=sector%2017")
    assert res_sec.status_code == 200
    places_sec = res_sec.json()
    assert len(places_sec) >= 1
    assert any("sector" in p["title"].lower() or "sector" in p["description"].lower() for p in places_sec)


def test_out_of_bounds_coordinates_rejected(client):
    """Verify that coordinate validation strictly rejects out-of-bounds latitude/longitude with HTTP 422."""
    invalid_payload = {
        "origin_name": "Connaught Place",
        "origin_coords": {"latitude": 125.0, "longitude": 77.2177},  # Invalid latitude (> 90)
        "destination_name": "Sector 14",
        "destination_coords": {"latitude": 28.6304, "longitude": 77.2177},
        "transport_mode": "CAB_OLA_UBER",
        "estimated_duration_minutes": 25,
        "check_in_interval_minutes": 15
    }
    res = client.post("/api/journey/start", json=invalid_payload)
    assert res.status_code == 422  # Unprocessable Entity


def test_hinglish_distress_phrase_in_chat_endpoint(client):
    """Verify that Hinglish duress phrases sent to /api/ai/chat trigger distress_detected: True."""
    payload = {
        "message": "bhaiya rasta galat le rahe hain aur gaadi nahi rok rahe",
        "journey_context": {
            "origin": "Rajiv Chowk Metro",
            "destination": "North Campus",
            "mode": "Auto"
        }
    }
    res = client.post("/api/ai/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["distress_detected"] is True
    assert data["urgency_level"] in ("HIGH", "CRITICAL")
    assert len(data["reply"]) > 0


