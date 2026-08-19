"""Unit tests for Journey Tracker and DSA ring buffer implementation."""

import pytest
from app.models.schemas import GPSCoordinate, LocationUpdateRequest, CheckInRequest, JourneyStatus
from app.services.journey_service import JourneyService, calculate_haversine_distance_km


def test_haversine_distance_calculation():
    """Verify O(1) Haversine great-circle distance algorithm."""
    # San Francisco to Oakland (~13.5 km)
    sf = GPSCoordinate(latitude=37.7749, longitude=-122.4194)
    oak = GPSCoordinate(latitude=37.8044, longitude=-122.2712)
    dist = calculate_haversine_distance_km(sf, oak)
    assert 12.0 <= dist <= 15.0

    # Same point distance must be 0.0
    dist_zero = calculate_haversine_distance_km(sf, sf)
    assert dist_zero == 0.0


def test_journey_creation_and_ring_buffer(sample_journey_request):
    """Verify journey creation seeds initial breadcrumb in O(1) ring buffer."""
    svc = JourneyService()
    journey = svc.create_journey(sample_journey_request)

    assert journey.journey_id.startswith("jrn_")
    assert journey.status == JourneyStatus.ACTIVE
    assert journey.breadcrumbs_count == 1
    assert journey.latest_coordinate.latitude == sample_journey_request.origin_coords.latitude


def test_ring_buffer_bounded_capacity(sample_journey_request):
    """Verify that the deque ring buffer never exceeds maxlen."""
    svc = JourneyService()
    journey = svc.create_journey(sample_journey_request)
    j_id = journey.journey_id

    # Append 150 coordinates (exceeding default maxlen of 100)
    for i in range(150):
        req = LocationUpdateRequest(
            journey_id=j_id,
            coordinate=GPSCoordinate(latitude=37.77 + (i * 0.0001), longitude=-122.41 + (i * 0.0001)),
            speed_kmh=25.0,
            battery_level_percent=90
        )
        svc.update_location(req)

    breadcrumbs = svc.get_breadcrumbs(j_id)
    assert len(breadcrumbs) <= 100
    # Latest breadcrumb must match the last inserted point
    assert breadcrumbs[-1].latitude == pytest.approx(37.77 + (149 * 0.0001), rel=1e-4)


def test_check_in_resets_timer(sample_journey_request):
    """Verify check-in updates last_check_in_at timestamp."""
    svc = JourneyService()
    journey = svc.create_journey(sample_journey_request)
    initial_check_in = journey.last_check_in_at

    check_in_req = CheckInRequest(journey_id=journey.journey_id, note="All clear")
    updated = svc.record_check_in(check_in_req)

    assert updated.last_check_in_at >= initial_check_in
